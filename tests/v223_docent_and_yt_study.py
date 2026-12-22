# -*- coding: utf-8 -*-
"""v223 검사 — 🏛️ AI 여행 도슨트 · 🎓 유튜브 학습(공유 인텐트 · 한 문장 병합 · 문장별 자동 멈춤 · 문장 노트) ·
⚠️ 알레르기 스캔 · 🆘 꾹~ 주의 배지 + 주의 문구

  ① 버전: versionCode 248 / versionName 1.0.120 · 1.0.120 9군데 · v223 공지 7개 국어 맨 위 · esprima · assets 일치
  ② 🏛️ AI 여행 도슨트: #v215LiveModes 5칩(일반·AI 쇼핑·약국·화장품·가격·면세·🏛️ 도슨트) 한 줄 컴팩트 CSS ·
       v215LiveModeSet('docent') · 라이브 안내 문구 · 토스트("박물관·유적지·작품을 찍으면 10초 오디오 도슨트 해설을 들려줘요") ·
       aiTravelPhotoPrompt 도슨트 분기(이름/시대 · 핵심 역사 · 감상 포인트 · 10초 해설) · i18n 7개 국어
  ③ 🎓 유튜브 학습: V215_FANS 🎥 라이브 부채꼴에 🎓 유튜브 학습 · 모달(#v223YtModal: 링크 입력·불러오기·🌐 번역 보기 ON/OFF) ·
       IFrame Player API · 자막 조회(AI_PROXY_URL + '?ytcap=') · 조각 자막 → 마침표(. ? !) 기준 한 문장 병합 ·
       문장 끝 자동 일시정지(광고 시간 제외) · 🔊 발음 듣기 / ▶️ 다음 문장 · 문장 기록 노트(localStorage jb223_yt_notes_v1 · 경량) ·
       구간 반복 · TTS · ⭐ 북마크 · ✕ 삭제 · 🗑️ 전체 비우기 · 공유 확인 팝업("이 영상을 학습할까요?") + window.jb223OnSharedUrl
  ④ Android: MainActivity ACTION_SEND(text/plain) 인텐트 필터 · onCreate/onNewIntent → window.jb223OnSharedUrl(url)
  ⑤ ⚠️ 알레르기 스캔: V215_FANS 🎥 라이브 부채꼴에 ⚠️ 알레르기 스캔 · 칩 8종(🥜🍤🥛🥚🌾🐟🫘🍑) + 직접 추가 · localStorage jb223_allergy_v1 ·
       성분표·메뉴 사진 → AI 대조(kind 'allergy' 프롬프트) → 빨간 경고 배너("🚨 주의! [땅콩] 성분 감지됨") / 초록 안전 배너("✅ 등록된 알레르기 성분이 보이지 않아요")
  ⑥ 🆘 꾹~ 주의 배지(#v223SosHoldBadge · #aiSosBtn 안) + SOS 주의 문구(#v223SosCaution · #sosModal 안) — 7개 국어 · 비한국어 한글 0건
  ⑦ quickjs: 도슨트 전환/힌트/토스트 · 자막 ID 파싱 · 문장 병합 · 로드→재생→문장 끝 자동 정지→노트 저장→다음 문장→구간 반복→북마크/삭제/비우기 ·
       번역 토글 · 알레르기 칩/직접 추가/위험·안전 배너 · 영어 UI 한글 0건

  python3 tests/v223_docent_and_yt_study.py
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
MANIFEST_P = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
MANIFEST = open(MANIFEST_P, encoding='utf-8').read() if os.path.exists(MANIFEST_P) else ''
SRC = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')


def kt(name):
    p = os.path.join(SRC, name)
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


MAIN_KT = kt('MainActivity.kt')

NONKO = ['en', 'ja', 'zh', 'th', 'vi', 'es']
LANGS = ['ko'] + NONKO
HANGUL = re.compile(r'[\uac00-\ud7af]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-96s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-96s %s' % (name, detail))


def cut(a, b, src):
    i = src.find(a)
    if i < 0:
        return ''
    j = src.find(b, i + len(a))
    return src[i:j] if j >= 0 else src[i:]


def nocomment(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'(^|[^:])//[^\n]*', r'\1', s)
    return s


print('v223 검사 —', path)

# ======================================================================
print('\n[① 버전 · 파일 · 문법 · 공지]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)\b', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([\d.]+)"', GRADLE_TXT)
check('gradle versionCode 320', vc is not None and int(vc.group(1)) == 320, vc.group(1) if vc else '')
check('gradle versionName 1.0.120', vn is not None and vn.group(1) == '1.0.120', vn.group(1) if vn else '')
check('푸터 1.0.120', '<div class="footver">June bee Version 1.0.120</div>' in html)
check('여행비서 버전 표기 1.0.120', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.120<', html) is not None)
check('appVersion 7개 국어 = 1.0.120',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.120'[^}]*es:'June bee Version 1\.0\.120'\}", html) is not None)
check('1.0.120 는 9군데 (푸터·여행비서·appVersion 7개)', html.count('1.0.120') == 9, str(html.count('1.0.120')))
check('1.0.22 잔재 0', html.count('1.0.22') == 0, str(html.count('1.0.22')))
check('v223 공지 카드 7개 국어', html.count('✨ June bee v223 ') == 7, str(html.count('✨ June bee v223 ')))
cards = re.findall(r'✨ June bee v223 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v223 공지 카드 7장 추출', len(cards) == 7, str(len(cards)))
badc = [c[:24] for idx, c in enumerate(cards) if idx > 0 and HANGUL.search(c)]
check('v223 공지 비한국어 6장 한국어 0건', len(cards) == 7 and not badc, str(badc[:3]))
check('v226 공지가 각 언어 맨 위(v225 카드보다 앞) · v223·v222 카드도 7개 국어 유지',
      html.find('✨ June bee v229 ') < html.find('✨ June bee v227 ')
      and html.count('✨ June bee v234 ') == 7
      and html.count('✨ June bee v223 ') == 7 and html.count('✨ June bee v222 ') == 7)
check('v223 공지 한국어 — 유튜브 학습·도슨트·알레르기·꾹~ 주의·번역 보기·문장 노트',
      len(cards) == 7 and all(k in cards[0] for k in ['유튜브 학습', '번역 보기 ON/OFF', '한 문장', '자동으로 멈춰요', '문장 기록 노트', '북마크', '도슨트', '10초', '알레르기 스캔', '경고', '안전 배너', '꾹~ 주의']),
      (cards[0][:80] if cards else ''))
check('v223 공지 비한국어에 YouTube study / Docent / Allergy scan / Hold 문구', len(cards) == 7 and all(
    any(k in cards[i] for k in ks) for i, ks in [
        (1, ['YouTube study', 'Show translation ON/OFF', 'Sentence notes', 'Docent', 'Allergy scan', 'Hold: SOS']),
        (2, ['YouTube学習', '翻訳表示 ON/OFF', '文の記録ノート', 'ドーセント', 'アレルギースキャン', '長押し注意']),
        (3, ['YouTube学习', '显示翻译 ON/OFF', '句子记录笔记', '讲解', '过敏扫描', '长按：SOS']),
        (4, ['เรียนกับ YouTube', 'แสดงคำแปล ON/OFF', 'บันทึกประโยค', 'ไกด์', 'สแกนภูมิแพ้', 'กดค้าง: SOS']),
        (5, ['Học qua YouTube', 'Hiện bản dịch ON/OFF', 'Ghi chú câu', 'Thuyết minh', 'Quét dị ứng', 'Giữ: SOS']),
        (6, ['Aprender con YouTube', 'Ver traducción ON/OFF', 'Notas de frases', 'Guía', 'Escaneo de alergias', 'Mantén: SOS'])]))
blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js = True
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js = False
        print('     esprima block %d:' % bi, str(e)[:160])
check('esprima — 모든 <script>', ok_js, '스크립트 %d블록' % len(blocks_js))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 🏛️ AI 여행 도슨트 — 라이브 HUD 5칩 한 줄 · 프롬프트 · 토스트]')
# ======================================================================
modes_mk = cut('<div id="v215LiveModes" role="group" aria-label="Live mode">', '</div>', html)
chip_ids = re.findall(r'data-v215mode="([^"]*)"', modes_mk)
check('#v215LiveModes 칩 5개 — 일반 · shop · pharm · price · docent 순서',
      chip_ids == ['', 'shop', 'pharm', 'price', 'docent'], str(chip_ids))
check('🏛️ 도슨트 칩 — data-v215lbl="liveDocent" · 기본 라벨 🏛️ 도슨트',
      'data-v215mode="docent"' in modes_mk and 'data-v215lbl="liveDocent"' in modes_mk
      and '>🏛️ 도슨트</button>' in modes_mk)
check('5칩 한 줄 컴팩트 CSS — #v215LiveModes flex nowrap · .v215lmode 30px/10px/패딩 6px · ≤380px 9.5px/5px (' + '실브라우저 360px 측정: ko 5칩 336px 안에 들어옴)' + ')',
      '#v215LiveModes{gap:3px;overflow-x:auto;flex-wrap:nowrap' in html
      and '.v215lmode{min-height:30px !important;padding:4px 6px !important;font-size:10px !important;letter-spacing:-.3px !important}' in html
      and '@media (max-width:380px){ #v215LiveModes{gap:2px} .v215lmode{padding:4px 5px !important;font-size:9.5px !important;letter-spacing:-.4px !important} }' in html)
check("v215LiveModeSet — 'docent' 허용", "if(m !== 'shop' && m !== 'pharm' && m !== 'price' && m !== 'docent') m = '';" in html)
check('v215LiveHintPaint — 도슨트 안내(liveHintDocent) 로 분기',
      "V215_LIVE_MODE === 'docent' ? 'liveHintDocent' : 'liveHintGeneral'" in html)
check('v217LiveToastText — 도슨트 토스트(liveToastDocent) 로 분기',
      "mode === 'docent' ? 'liveToastDocent' : 'liveToastGeneral'" in html)
i_txt = cut('  var V215_I18N = {', '\n\n  };', html)
check('도슨트 i18n — liveDocent · liveHintDocent · liveToastDocent 7개 국어',
      all(k in i_txt for k in ['liveDocent:{ko:\'🏛️ 도슨트\'', 'liveHintDocent:{', 'liveToastDocent:{']))
check('도슨트 토스트 한국어 — "박물관·유적지·작품을 찍으면 10초 오디오 도슨트 해설을 들려줘요"',
      "liveToastDocent:{ko:'박물관·유적지·작품을 찍으면 10초 오디오 도슨트 해설을 들려줘요'" in i_txt)
ap_src = cut('  function aiTravelPhotoPrompt(kind, langName){', '\n  /* ==== v147 ai-ring', html)
docent_p = ap_src[ap_src.find("} else if(v215lm === 'docent'){"):]
check('aiTravelPhotoPrompt — 🏛️ 도슨트 분기 (이름·시대 → 핵심 역사·배경 → 감상 포인트 · 10초 해설 · 친근한 도슨트)',
      "v215lm === 'docent'" in ap_src and 'Docent mode' in docent_p
      and 'name and period or era' in docent_p and 'key history or background' in docent_p
      and 'must not miss' in docent_p and '10 seconds read aloud' in docent_p and 'friendly museum docent' in docent_p,
      'len=%d' % len(docent_p))
check('도슨트 응답은 기존 askAi → speakText TTS 읽어 주기 경로 그대로 (설정 언어)',
      'speakText(cleanAns, aiLang, null, { duck: true });' in html and 'var aiLang = o.speakLang || ((\'aiLangSel\')' in html.replace("$(", ""))

# ======================================================================
print('\n[③ 🎓 유튜브 학습 — 부채꼴 · 모달 · 자막 · 문장 병합 · 자동 멈춤 · 문장 노트]')
# ======================================================================
fans = cut('  var V215_FANS = [', '  var V215_WX_FAN', html)
live_fan = cut("{ id:'aiLiveBtn', key:'live'", '] },', fans)
check('v240 — 🎥 라이브 부채꼴 복원: aiShop·aiPharm·aiPrice·ytStudy·allergyScan (drawer 없음), 서랍 도구 목록에도 유지',
      all(x in live_fan for x in ["{ id:'aiShop'", "{ id:'aiPharm'", "{ id:'aiPrice'", "{ id:'ytStudy', ico:'🎓', k:'q_ytStudy' }", "{ id:'allergyScan', ico:'⚠️', k:'q_allergyScan' }"])
      and "{ id:'drawer', ico:'🧰'" not in live_fan
      and "{ id:'ytStudy', ico:'🎓', k:'q_ytStudy', g:'weather' }" in html and "{ id:'allergyScan', ico:'⚠️', k:'q_allergyScan', g:'safe' }" in html)
check('v215Run — ytStudy → v223YtOpen() · allergyScan → v223AllergyOpen()',
      "if(a === 'ytStudy'){ try{ if(typeof v223YtOpen === 'function') return v223YtOpen(); }catch(eYt0){} return false; }" in html
      and "if(a === 'allergyScan'){ try{ if(typeof v223AllergyOpen === 'function') return v223AllergyOpen(); }catch(eAl0){} return false; }" in html)
yt_mk = cut('<div id="v223YtModal" hidden', '<!-- ==== v223 🎓 유튜브 공유 확인 팝업', html)
check('🎓 유튜브 학습 모달 마크업 (v236) — 🎤 AI 마이크 · [🔗 URL][📥 불러오기][🌐 번역 ON] · 접힌 URL · 가운데 번역 중 오버레이 · 언어 선택 · 카드 · 노트',
      all(x in yt_mk for x in ['id="v223YtUrl"', 'placeholder="유튜브 링크 붙여넣기"', 'id="v223YtUrlRow" hidden', 'id="v223YtUrlToggle"',
                                'id="v223YtMicBtn"', 'id="v223YtSearch"', 'id="v223YtSearchBtn"',
                                'id="v223YtLoadBtn"', '>📥 불러오기</button>', 'id="v223YtTrBtn"', '>🌐 번역 ON</button>',
                                'id="v223YtStatus"', 'id="v223YtFrame"', 'id="v223YtBufOverlay" hidden', 'id="v223YtBufText">번역 중<',
                                'id="v236YtSrcLang"', 'id="v236YtToLang"', 'id="v232YtCapBtn"', '>🎧 영상 자동 멈춤</button>',
                                'id="v232YtAutoResumeBtn"', 'id="v223YtCurBox"', 'id="v223YtOrig"', 'id="v223YtTrans"',
                                'id="v223YtSpeakBtn"', '>🔊 발음 듣기</button>', 'id="v223YtNextBtn"', '>▶️ 다음 문장</button>',
                                'id="v223YtNotesHeadLab"', '>📝 문장 기록 노트<', 'id="v223YtClearBtn"', '>🗑️ 전체 비우기</button>', 'id="v223YtNotes"'])
      and 'id="v223YtRecChips"' not in yt_mk and '추천 학습 영상' not in yt_mk)
share_mk = cut('<div id="v223YtSharePrompt" hidden', '<!-- ==== v223 ⚠️ 알레르기 스캔', html)
check('공유 확인 팝업 — "이 영상을 학습할까요?" · 취소/학습하기',
      'id="v223YtShareTitle"' in share_mk and '이 영상을 학습할까요?' in share_mk
      and 'id="v223YtShareNo"' in share_mk and 'id="v223YtShareYes"' in share_mk and '✅ 학습하기' in share_mk)
check('저장 키 — jb223_yt_notes_v1 · jb223_yt_tr_v1 · jb223_allergy_v1 · 경량 상한 V223_YT_MAX_NOTES = 120 · 150000자 상한',
      "V223_LS_YT_NOTES = 'jb223_yt_notes_v1'" in html and "V223_LS_YT_TR = 'jb223_yt_tr_v1'" in html
      and "V223_LS_ALLERGY = 'jb223_allergy_v1'" in html and 'var V223_YT_MAX_NOTES = 120;' in html
      and 'raw.length > 150000' in html)
check('YouTube IFrame Player API — https://www.youtube.com/iframe_api · window.onYouTubeIframeAPIReady · new window.YT.Player',
      "'https://www.youtube.com/iframe_api'" in html and 'window.onYouTubeIframeAPIReady' in html and 'new window.YT.Player' in html)
check("자막 조회 — AI_PROXY_URL + '?ytcap=' + id + '&lang='", "base + '?ytcap=' + encodeURIComponent(id) + '&lang=' + encodeURIComponent(lang || v215UiLang() || 'en')" in html)
check('자막 없음 안내 — "자막이 없는 영상이에요" (v223YtNoCaption ko)', "v223YtNoCaption:{ko:'자막이 없는 영상이에요'" in i_txt)
merge_src = nocomment(cut('  function v223YtSentences(segs){', '\n  /* ---- v223 ③', html))
check('v223YtNoise — [♪♪♪] · [Music] · ♪ 같은 비-말소리 자막 조각은 건너뜀 · 모달 제목 🎓 중복 없음',
      'function v223YtNoise(t){' in html and 'if(v223YtNoise(tx)) continue;' in html
      and "v223YtSetTitle('🎓 ' + v215T('v223YtTitle'))" not in html
      and "v223YtSetTitle(v215T('v223YtTitle'));" in html)
check('v223YtSentences — 마침표(. ? !) 기준 문장 병합 · 큰 공백(>2500ms) 문장 분리 · 220자 상한',
      "/[.?!。？！…][\"'”’)\\]]*$/.test(cur.w)" in merge_src and '(s - cur.e) > 2500' in merge_src
      and 'cur.w.length >= 220' in merge_src and 'cur.e = e;' in merge_src and 'cur.s = s' not in merge_src)
tick_src = nocomment(cut('  function v223YtTick(){', '\n  function v223YtTickStart', html))
check('v223YtTick — 광고 시간 제외(Math.abs(dur - V223_YT.dur) > 4) · 문장 end 도달 시 pauseVideo() · v223YtShow(pf)',
      'Math.abs(dur - V223_YT.dur) > 4' in tick_src and 't >= sents[pf].e' in tick_src
      and 'P.pauseVideo()' in tick_src and 'v223YtShow(pf)' in tick_src)
check('v223YtShow — 원문 · 번역 보기 ON 일 때 번역 표시 · 문장 노트 자동 저장(원문·start·end·videoId·bookmark)',
      'v223YtNoteAdd({ w:s.w, t:(s.t || \'\'), s:s.s, e:s.e, v:V223_YT.videoId, b:0 })' in html
      and "tr.hidden = !V223_YT.trOn" in html and "v223YtTranslate(s, noteIdx)" in html)
check('문장 노트 항목 — 구간 반복(replay) · 🔊 TTS(speak) · ⭐ 북마크(book) · ✕ 삭제(del) · 🗑️ 전체 비우기',
      "data-v223-yt-act=\"replay\"" in html and "data-v223-yt-act=\"speak\"" in html
      and "data-v223-yt-act=\"book\"" in html and "data-v223-yt-act=\"del\"" in html
      and "on('v223YtClearBtn', 'click'" in html and 'v223YtNotesSave([]); v223YtNotesPaint();' in html)
replay_src = nocomment(cut('  function v223YtReplayNote(note){', '\n  function v223YtNotesClick', html))
check('v223YtReplayNote — 그 문장 구간(start~end)만 다시 재생 (seekTo · replay {s,e} → end 에서 pause)',
      'V223_YT.replay = { s:curS.s, e:curS.e, i:si }' in replay_src and 'P.seekTo(curS.s / 1000, true)' in replay_src
      and 'P.playVideo()' in replay_src and 'if(t >= V223_YT.replay.e)' in tick_src)
check('window.jb223OnSharedUrl = v223YtShareAsk 노출 · 확인 시 v223YtOpen(url) 로 자동 로드·재생',
      "window.jb223OnSharedUrl = function(u){ return v223YtShareAsk(String(u || '')); };" in html
      and "function v223YtShareOk(){" in html and "return v223YtOpen(url || '');" in html)
check('번역 — gtxTranslate(s.w, from, to) 재사용 · 번역 결과 노트에도 저장',
      "gtxTranslate(s.w, from, to)" in html and 'list[noteIdx].t = s.t; v223YtNotesSave(list); v223YtNotesPaint();' in html)
check('유튜브 학습 i18n 키 — v223Yt* 7개 국어 (v223YtTitle · v223YtTrOn/Off · v223YtSpeakBtn · v223YtNextBtn · v223YtNotesHead · v223YtReplay · v223YtShareAsk 등)',
      all(k in i_txt for k in ['v223YtTitle:{', 'v223YtUrlPh:{', 'v223YtLoadBtn:{', 'v223YtTrOn:{ko:\'🌐 번역 ON\'', 'v223YtTrOff:{ko:\'🌐 번역 OFF\'',
                                'v223YtSpeakBtn:{ko:\'🔊 발음 듣기\'', 'v223YtNextBtn:{ko:\'▶️ 다음 문장\'', 'v223YtNotesHead:{ko:\'📝 문장 기록 노트\'',
                                'v223YtShareAsk:{ko:\'이 영상을 학습할까요?\'', 'v223YtReplay:{', 'v223YtClearAll:{']))

# ======================================================================
print('\n[④ Android — 공유 인텐트 ACTION_SEND → window.jb223OnSharedUrl]')
# ======================================================================
act = cut('<activity', '>', cut('android:name=".MainActivity"', '</activity>', MANIFEST))
check('AndroidManifest MainActivity — ACTION_SEND(text/plain) 인텐트 필터',
      'android.intent.action.SEND' in MANIFEST and 'android:mimeType="text/plain"' in MANIFEST
      and MANIFEST.find('android.intent.action.SEND') > MANIFEST.find('android:name=".MainActivity"')
      and MANIFEST.find('android.intent.action.SEND') < MANIFEST.find('android:name=".WidgetMiniTranslateActivity"'))
check('MainActivity.kt — sharedUrlFromIntent · onCreate/onNewIntent · window.jb223OnSharedUrl(url) · 지연 전달(pendingSharedUrl)',
      'fun sharedUrlFromIntent(' in MAIN_KT and 'sharedUrlFromIntent(intent)' in MAIN_KT
      and 'deliverSharedUrl()' in MAIN_KT and 'pendingSharedUrl' in MAIN_KT
      and 'window.jb223OnSharedUrl' in MAIN_KT and 'ACTION_SEND' in MAIN_KT
      and 'Intent.EXTRA_TEXT' in MAIN_KT)
oncreate_part = cut('override fun onCreate(savedInstanceState: Bundle?) {', 'override fun onSaveInstanceState', MAIN_KT)
onnew_part = cut('override fun onNewIntent(intent: Intent?) {', '// ====', MAIN_KT)
check('onCreate · onNewIntent 에서 sharedUrlFromIntent 호출 · onPageFinished 뒤 deliverSharedUrl 전달',
      'sharedUrlFromIntent(intent)' in oncreate_part and 'sharedUrlFromIntent(intent)' in onnew_part
      and 'ui.postDelayed({ deliverSharedUrl() }' in MAIN_KT)

# ======================================================================
print('\n[⑤ ⚠️ 알레르기 스캔 — 칩 8종 · 직접 추가 · AI 대조 · 경고/안전 배너]')
# ======================================================================
al_mk = cut('<div id="v223AllergyModal" hidden', '<!-- ==== /v223 ==== -->', html)
check('⚠️ 알레르기 스캔 모달 마크업 — 칩 영역 · 직접 추가 · 📷 사진 찍기 · 🖼️ 앨범 · 배너 · 결과',
      all(x in al_mk for x in ['id="v223AlTitle"', 'id="v223AlChips"', 'id="v223AlCustomInp"', 'id="v223AlCustomAdd"',
                                'id="v223AlCamBtn"', '📷 성분표·메뉴 사진 찍기', 'id="v223AlAlbumBtn"', 'id="v223AlCam"', 'id="v223AlAlbum"',
                                'id="v223AlBanner"', 'id="v223AlResult"', 'id="v223AlBusy"']))
al_src = cut('  var V223_AL_BUILTIN = [', '];', html)
check('알레르기 칩 8종 — 🥜 땅콩·견과류 · 🦐 갑각류 · 🥛 유제품 · 🥚 계란 · 🌾 밀·글루텐 · 🐟 생선 · 🫘 대두 · 🍑 복숭아',
      all(x in al_src for x in ["id:'peanut', ico:'🥜'", "id:'crustacean', ico:'🦐'", "id:'dairy', ico:'🥛'", "id:'egg', ico:'🥚'",
                                 "id:'wheat', ico:'🌾'", "id:'fish', ico:'🐟'", "id:'soy', ico:'🫘'", "id:'peach', ico:'🍑'"])
      and all(x in al_src for x in ['땅콩·견과류', '갑각류', '유제품', '계란', '밀·글루텐', '생선', '대두', '복숭아']))
check('v215I18N — q_allergyScan · v223Al* 7개 국어 · 알레르기 사진 입력 kind:\'allergy\'',
      "q_allergyScan:{ko:'알레르기 스캔'" in i_txt and 'v223AlDanger:{' in i_txt and 'v223AlSafe:{' in i_txt
      and "kind:'allergy'" in html)
ap_allergy = cut("    if(kind === 'allergy'){", "    var s = 'You are a friendly", html)
check('aiTravelPhotoPrompt — 알레르기 대조 프롬프트 (내 알레르기 목록 · 원문 단어 · danger/safe/check JSON · 교차 오염 주의)',
      'allergy safety assistant' in ap_allergy and 'v223AllergyPromptList' in ap_allergy
      and '"level":"danger|safe|check"' in ap_allergy and 'Compare the ingredients' in ap_allergy
      and 'danger' in ap_allergy and 'safe' in ap_allergy)
check('askAi — kind \'allergy\' → v223AllergyTake(ans, cleanAns) 로 구조화 결과 처리',
      'if(o.kind === \'allergy\'){' in html and 'v223AllergyTake(ans || \'\', cleanAns)' in html)
check('빨간 경고 배너 — "🚨 주의! [{name}] 성분 감지됨" (ko) · 초록 안전 배너 — "✅ 등록된 알레르기 성분이 보이지 않아요" (ko)',
      "v223AlDanger:{ko:'🚨 주의! [{name}] 성분 감지됨'" in i_txt
      and "v223AlSafe:{ko:'✅ 등록된 알레르기 성분이 보이지 않아요'" in i_txt
      and "#v223AlBanner.danger{background:#fee2e2;color:#b91c1c;border:2px solid #ef4444}" in html
      and "#v223AlBanner.safe{background:#dcfce7;color:#166534;border:2px solid #22c55e}" in html)
check('알레르기 배너 그리기 — danger → v215T(\'v223AlDanger\', { name: nm }) · safe → v215T(\'v223AlSafe\') · 발견 원문/이유 표시',
      "v223AllergyBanner('danger', v215T('v223AlDanger', { name: nm }))" in html
      and "v223AllergyBanner('safe', v215T('v223AlSafe'))" in html
      and "v215T('v223AlFound')" in html and "v215T('v223AlReason')" in html)
check('직접 추가 — v223AllergyAddCustom (24자 제한 · 중복 방지 · 선택 추가 · localStorage jb223_allergy_v1 저장)',
      'function v223AllergyAddCustom(txt){' in html and 'v.length > 24' in html
      and 'v223AllergySave(V223_AL);' in html and "V223_LS_ALLERGY = 'jb223_allergy_v1'" in html)

# ======================================================================
print('\n[⑥ 🆘 꾹~ 주의 배지 · SOS 주의 문구 — 7개 국어]')
# ======================================================================
brp = cut('function v205BottomRowPaint(){', '\n}\n', html)
check('v205BottomRowPaint — 🆘 아이콘을 다시 칠해도 #v223SosHoldBadge 배지를 다시 붙이고 title/aria-label 유지(배지 글자가 label 로 새지 않음)',
      "hb.id = 'v223SosHoldBadge'" in brp and "el.appendChild(hb)" in brp and "v215T('v223SosHold')" in brp
      and "list[i][0] !== 'aiSosBtn'" in brp and 'cur.length > 4' not in brp)
check('#aiSosBtn 안 #v223SosHoldBadge — ⚠️ 꾹~ 주의 · 선명한 빨간 알약 배지 CSS + 다크모드',
      '<span id="v223SosHoldBadge" aria-hidden="true">⚠️ 꾹~ 주의</span>' in html
      and '#v223SosHoldBadge{position:absolute;left:50%;bottom:-9px' in html
      and 'border:1.5px solid #fca5a5' in html and 'background:#fef2f2;color:#dc2626' in html
      and 'html[data-theme="dark"] #v223SosHoldBadge{' in html)
check('#sosModal 안 #v223SosCaution — 경고 카드(연한 빨강 바탕·진한 테두리·굵은 제목 ⚠️ 꼭 확인해 주세요)',
      'id="v223SosCaution"' in cut('<div id="sosModal" hidden>', '<!-- ==== /v158', html)
      and 'id="v223SosCautionTitle">⚠️ 꼭 확인해 주세요<' in html
      and '#v223SosCaution{margin:10px 0 6px;padding:12px 13px;border-radius:14px;border:2px solid #ef4444;' in html
      and 'background:#fef2f2' in html and 'html[data-theme="dark"] #v223SosCaution{' in html)
check('SOS 주의 문구 한국어 — 긴급번호 직접 전화 + 통신·GPS·배터리·앱 상태 보조 기능 안내',
      "v223SosCautionTx:{ko:'⚠️ 위급한 상황에서는 즉시 현지 긴급번호(112·119·911 등)로 직접 전화해 주세요. 문자·음성 SOS와 실시간 위치 추적은 통신·GPS·배터리·앱 실행 상태에 따라 작동하지 않을 수 있는 보조 기능입니다.'" in i_txt)
check('v223SosHold · v223SosCautionTitle · v223SosCautionTx 7개 국어 값 완비',
      all(k in i_txt for k in ['v223SosHold:{ko:', 'v223SosCautionTitle:{ko:', 'v223SosCautionTx:{ko:']))

# ======================================================================
print('\n[⑦ i18n — v223 키 전부 7개 국어 · 비한국어 한글 0건]')
# ======================================================================
lines = i_txt.split('\n')
keys_all = {}
for ln in lines:
    m = re.match(r'\s{4}([A-Za-z0-9_]+):\{(.*)\},?\s*$', ln)
    if m:
        keys_all[m.group(1)] = m.group(2)
v223k = sorted([k for k in keys_all if k.startswith('v223')] + ['liveDocent', 'liveHintDocent', 'liveToastDocent', 'q_ytStudy', 'q_allergyScan'])
check('V215_I18N v223 키 53개 이상 존재', len(v223k) >= 53 and all(k in keys_all for k in v223k), str(len(v223k)))
bad7, nohang = [], []
for k in v223k:
    body = keys_all.get(k, '')
    for lg in LANGS:
        mm = re.search(r"(?:^|, )%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad7.append(k + '.' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            nohang.append(k + '.' + lg)
check('V215_I18N v223 키 — 7개 국어 값 완비 · 비한국어 한글 0건', not bad7 and not nohang, str((bad7[:3], nohang[:3])))

# ======================================================================
print('\n[⑧ quickjs — 도슨트 · 유튜브 학습 · 알레르기 스캔 · SOS]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v223 JS 블록 추출', len(V215_JS) > 150000 and 'function v223YtSentences' in V215_JS
      and 'function v223AllergyTake' in V215_JS and 'function v223SosPaint' in V215_JS, str(len(V215_JS)))

v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

v222_test_path = os.path.join(HERE, 'v222_layout_bgm_onetouch.py')
v222_src = open(v222_test_path, encoding='utf-8').read()
hi = v222_src.find("HARNESS = r'''")
hj = v222_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v222_src[hi + len("HARNESS = r'''"):hj]

MY_HARNESS = r'''
['v223YtModal','v223YtTitle','v223YtUrl','v223YtUrlRow','v223YtUrlToggle','v223YtLoadBtn','v223YtTrBtn','v223YtStatus','v223YtFrame',
 'v223YtBufOverlay','v223YtBufText','v236YtSrcLang','v236YtToLang','v223YtMicBtn','v223YtSearch','v223YtSearchBtn','v223YtResults',
 'v232YtFoldBtn','v232YtCapBtn','v232YtCapStatus','v232YtAutoResumeBtn',
 'v223YtCurBox','v223YtOrig','v223YtTrans','v223YtSpeakBtn','v223YtNextBtn','v223YtNotesHead','v223YtNotesHeadLab','v223YtClearBtn','v223YtNotes',
 'v223YtSharePrompt','v223YtShareTitle','v223YtShareUrl','v223YtShareNo','v223YtShareYes',
 'v223AllergyModal','v223AlTitle','v223AlIntro','v223AlChips','v223AlCustomInp','v223AlCustomAdd','v223AlCamBtn','v223AlAlbumBtn','v223AlCam','v223AlAlbum','v223AlBusy','v223AlThumb','v223AlBanner','v223AlResult',
 'v223SosHoldBadge','v223SosCautionTitle','v223SosCautionTx','v223PassportTopBtn','v223PassportTopTx','v223PassportTopSub','head'].forEach(__el2);
__els['v223YtModal'].hidden = true;
__els['v223YtSharePrompt'].hidden = true;
__els['v223AllergyModal'].hidden = true;
__els['v223YtCurBox'].hidden = true;
__els['v223YtTrans'].hidden = true;
__els['v223YtUrlRow'].hidden = true;
__els['v223YtBufOverlay'].hidden = true;
__els['v223AlBanner'].hidden = true;
__els['v223AlBusy'].hidden = true;
Object.keys(__els).forEach(function(k){ var e = __els[k]; if(!e.appendChild) e.appendChild = function(c){ this._kids = this._kids || []; this._kids.push(c); }; });

var __dce = 0;
document.createElement = function(tag){
  var e = __mkEl('_ce_' + tag + '_' + (++__dce));
  e.tagName = String(tag).toUpperCase(); e.children = []; e._kids = [];
  e.appendChild = function(c){ this.children.push(c); this._kids.push(c); return c; };
  e.click = function(){};
  return e;
};
document.head = __els['head']; document.body.appendChild = document.body.appendChild || function(){};

/* 🎓 YouTube IFrame Player 모의 */
var __players = [];
window.YT = { Player: function(id, opts){
  var self = this;
  this.id = id; this.opts = opts || {}; this.videoId = (opts || {}).videoId || '';
  this.playerVars = (opts || {}).playerVars || {};
  this.state = -1; this.time = 0; this.dur = 0; this.paused = true;
  this.seeks = []; this.playCount = 0; this.pauseCount = 0; this.loads = [];
  __players.push(this);
  this.playVideo = function(){ this.playCount++; this.paused = false; this.state = 1;
    if(this.opts.events && this.opts.events.onStateChange) this.opts.events.onStateChange({ target:this, data:1 }); };
  this.pauseVideo = function(){ this.pauseCount++; this.paused = true; this.state = 2; };
  this.seekTo = function(t){ this.seeks.push(t); this.time = t; };
  this.loadVideoById = function(vid){ this.loads.push(vid); this.videoId = vid; this.playVideo(); };
  this.cueVideoById = function(vid){ this.videoId = vid; this.state = 5; };
  this.getCurrentTime = function(){ return this.time; };
  this.getDuration = function(){ return this.dur; };
  this.getVideoData = function(){ return { video_id: this.videoId }; };
}};

var __ytcapReply = null, __ytcapCalls = [];
var __origFetchYT = fetch;
function fetch(url, opts){
  url = String(url);
  if(url.indexOf('ytcap=') >= 0){
    __ytcapCalls.push(url);
    if(__ytcapReply) return __resp(200, JSON.stringify(__ytcapReply));
    return __resp(200, JSON.stringify({ ok:true, videoId:'x', title:'', lang:'', segs:[], noCaption:true }));
  }
  return __origFetchYT(url, opts);
}

var __gtxCalls = [];
function gtxTranslate(q, from, to){
  __gtxCalls.push({ q:q, from:from, to:to });
  return Promise.resolve('[' + to + '] ' + q);
}
var __speak2 = [];
function speakText(t, lang, unused, o){ __speak2.push({ t:String(t), lang:String(lang || ''), o:o || null }); }
function stopSpeak(){ __speak2.push({ t:'__stop__', lang:'', o:null }); }

var __toast2 = [];
function toast(m){ __toast2.push(String(m)); }
var __alFiles = [];
function resizePhoto(file, rot, opt){ __alFiles.push({ file:file, opt:opt || null }); return Promise.resolve({ dataUrl:'data:image/jpeg;base64,QUJD', w:10, h:10 }); }
function aiB64Of(u){ var s = String(u || ''); var i = s.indexOf(','); return i >= 0 ? s.slice(i + 1) : s; }
function aiPhotoResizeOpts(menu){ return { maxDim:800, quality:0.72, maxChars:220000 }; }
var __askCalls = [];
function askAi(q, o){ __askCalls.push({ q:q, o:o || null }); return true; }
'''


def flush(ctx, n=800):
    for _ in range(n):
        try:
            if not ctx.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:200])
            break


ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(MY_HARNESS)
ctx.eval(V215_JS)
flush(ctx)


def J(code):
    return json.loads(ctx.eval(code))


# ---- ⑧-1 도슨트 — 라이브 모드 전환 · 힌트 · 토스트 · 창 안내 문구 ----
d0 = J(r'''
__out = {};
var J15 = window.jb215;
__out.setDoc = J15.liveMode('docent');
__out.mode = J15.liveModeNow();
__out.winMode = window.__jb215LiveMode;
__out.hint = __els['liveFullHint'].textContent;
__out.toast = __els['v217LiveToast'].textContent;
__out.toastShown = (__els['v217LiveToast'].hidden === false);
J15.liveMode('shop'); __out.shopHint = __els['liveFullHint'].textContent;
J15.liveMode(''); __out.backHint = __els['liveFullHint'].textContent;
__out.modeBack = J15.liveModeNow();
__out.applied = window.jb215.applyLang();
JSON.stringify(__out);
''')
check('quickjs: 🏛️ 도슨트 모드 — liveMode(\'docent\') → __jb215LiveMode="docent" · 힌트 liveHintDocent · 토스트 "박물관·유적지·작품을 찍으면 10초 오디오 도슨트 해설을 들려줘요"',
      d0.get('setDoc') is True and d0.get('mode') == 'docent' and d0.get('winMode') == 'docent'
      and '도슨트 모드' in (d0.get('hint') or '') and (d0.get('toast') or '') == '박물관·유적지·작품을 찍으면 10초 오디오 도슨트 해설을 들려줘요'
      and d0.get('toastShown') is True, str(d0)[:300])
check('quickjs: 도슨트 → 다른 모드(shop) · 일반(\'\') 로 되돌리기', 'AI 쇼핑' in (d0.get('shopHint') or '')
      and '이 화면 설명' in (d0.get('backHint') or '') and d0.get('modeBack') == '' and d0.get('applied') is True)

# ---- ⑧-2 알레르기 스캔 — 칩 · 직접 추가 · 저장 · AI 대조 결과 배너 ----
d1 = J(r'''
__out = {};
var JA = window.jb223.allergy;
__out.open = JA.open();
__out.modalShown = (__els['v223AllergyModal'].hidden === false);
__out.chipsHtml = __els['v223AlChips'].innerHTML;
__out.chipsCount = (__els['v223AlChips'].innerHTML.match(/data-v223-al-chip=/g) || []).length;
__out.builtin = JA.builtin.length;
/* 칩 클릭 — 땅콩 (id=peanut) */
JA.chipsClick({ target:{ getAttribute:function(k){ return k === 'data-v223-al-chip' ? 'peanut' : null; }, parentNode:null } });
JA.chipsClick({ target:{ getAttribute:function(k){ return k === 'data-v223-al-chip' ? 'dairy' : null; }, parentNode:null } });
__out.sel = JA.state().sel.slice();
__out.saved = __store['jb223_allergy_v1'];
/* 직접 추가 */
JA.addCustom('참깨');
__out.custom = JA.state().custom.slice();
__out.sel2 = JA.state().sel.slice();
__out.saved2 = __store['jb223_allergy_v1'];
__out.promptList = JA.promptList();
/* 위험 결과 */
var dng = JA.take('```json\n{"level":"danger","matched":["땅콩"],"found":["peanuts","ground nut"],"reason":"성분표에 peanuts 가 보여요","text":"땅콩이 들어 있어요. 드시지 마세요."}\n```', 'fallback');
JA.resultPaint(null);
__out.dngLevel = dng.level; __out.dngMatched = dng.matched;
__out.dngBanner = __els['v223AlBanner'].textContent;
__out.dngCls = __els['v223AlBanner'].className;
__out.dngHidden = __els['v223AlBanner'].hidden;
__out.dngResult = __els['v223AlResult'].innerHTML;
/* 안전 결과 */
var sf = JA.take('{"level":"safe","matched":[],"found":[],"reason":"우유, 계란, 밀만 들어 있어요","text":"등록된 알레르기 성분이 보이지 않아요."}', 'safe text');
JA.resultPaint(null);
__out.sfLevel = sf.level;
__out.sfBanner = __els['v223AlBanner'].textContent;
__out.sfCls = __els['v223AlBanner'].className;
/* 확인 필요 */
JA.take('{"level":"check","text":"사진이 흐려요"}', 'x'); JA.resultPaint(null);
__out.ckCls = __els['v223AlBanner'].className;
/* 사진 촬영 → kind allergy 로 askAi 호출 */
__out.scan = JA.scanFile({ size:100 });
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: ⚠️ 알레르기 모달 — 칩 8개(🥜🍤🥛🥚🌾🐟🫘🍑) · 열림',
      d1.get('open') is True and d1.get('modalShown') is True and d1.get('builtin') == 8
      and d1.get('chipsCount') == 8 and '땅콩·견과류' in (d1.get('chipsHtml') or '') and '복숭아' in (d1.get('chipsHtml') or ''))
check('quickjs: 칩 선택 → localStorage jb223_allergy_v1 저장 · 직접 추가(참깨) → 칩 + 선택 + 프롬프트 목록에 포함',
      d1.get('sel') == ['peanut', 'dairy'] and '"peanut"' in (d1.get('saved') or '')
      and d1.get('custom') == ['참깨'] and 'x:0' in (d1.get('sel2') or []) and '참깨' in (d1.get('saved2') or '')
      and 'peanut' in (d1.get('promptList') or '') and '참깨' in (d1.get('promptList') or ''))
check('quickjs: 위험 결과 → 빨간 배너 "🚨 주의! [땅콩] 성분 감지됨" (class danger) · 원문 peanuts/ground nut · 이유 표시',
      d1.get('dngLevel') == 'danger' and d1.get('dngMatched') == ['땅콩']
      and d1.get('dngBanner') == '🚨 주의! [땅콩] 성분 감지됨' and 'danger' in (d1.get('dngCls') or '')
      and d1.get('dngHidden') is False
      and 'peanuts' in (d1.get('dngResult') or '') and '성분표에 peanuts' in (d1.get('dngResult') or ''))
check('quickjs: 안전 결과 → 초록 배너 "✅ 등록된 알레르기 성분이 보이지 않아요" (class safe) · 확인 필요 → check 배너',
      d1.get('sfLevel') == 'safe' and d1.get('sfBanner') == '✅ 등록된 알레르기 성분이 보이지 않아요'
      and 'safe' in (d1.get('sfCls') or '') and 'check' in (d1.get('ckCls') or ''))
check('quickjs: 사진 촬영 → resizePhoto(메뉴판 해상도) → askAi(kind:\'allergy\') 호출',
      d1.get('scan') is True)

d1b = J(r'''
__out = {};
__out.ask = __askCalls.length ? __askCalls[__askCalls.length - 1] : null;
__out.askKind = __out.ask && __out.ask.o ? __out.ask.o.kind : '';
__out.askPhoto = __out.ask && __out.ask.o ? !!__out.ask.o.photo : false;
__out.alFiles = __alFiles.length;
__out.alOpt = __alFiles.length ? __alFiles[__alFiles.length - 1].opt : null;
__out.photoLen = (typeof aiPhotoB64 === 'string') ? aiPhotoB64.length : -1;
__out.modalStill = (__els['v223AllergyModal'].hidden === false);
JSON.stringify(__out);
''')
check('quickjs: askAi({photo:true, kind:"allergy"}) · 메뉴판 해상도 opt(maxDim 800) · 모달 유지',
      d1b.get('askKind') == 'allergy' and d1b.get('askPhoto') is True and (d1b.get('alFiles') or 0) >= 1
      and (d1b.get('alOpt') or {}).get('maxDim') == 800 and d1b.get('photoLen') == 4 and d1b.get('modalStill') is True, str(d1b))

# ---- ⑧-3 🎓 유튜브 학습 — 파싱 · 문장 병합 ----
d2 = J(r'''
__out = {};
var J23 = window.jb223;
__out.id1 = J23.parseId('https://www.youtube.com/watch?v=dQw4w9WgXcQ');
__out.id2 = J23.parseId('https://youtu.be/dQw4w9WgXcQ?t=33');
__out.id3 = J23.parseId('https://www.youtube.com/shorts/abcdefghijk');
__out.id4 = J23.parseId('https://www.youtube.com/live/ABCDEFGH12-?si=xyz');
__out.id5 = J23.parseId('공유 문구 https://youtu.be/dQw4w9WgXcQ 입니다');
__out.id6 = J23.parseId('dQw4w9WgXcQ');
__out.idBad = J23.parseId('https://example.com/hello');
var segs = [
  { s:-100, d:100, t:'[♪♪♪]' },
  { s:0, d:3000, t:'Never gonna' },
  { s:3000, d:3000, t:'give you up.' },
  { s:6000, d:3000, t:'Never gonna let' },
  { s:9000, d:3000, t:'you down!' },
  { s:12000, d:2000, t:'질문' },
  { s:14000, d:2000, t:'있나요?' }
];
var sents = J23.sentences(segs);
__out.n = sents.length;
__out.s0 = sents[0]; __out.s1 = sents[1]; __out.s2 = sents[2];
JSON.stringify(__out);
''')
check('quickjs: 유튜브 ID 추출 — watch / youtu.be / shorts / live / 공유 문구 / 원본 ID · 잘못된 URL → \'\'',
      d2.get('id1') == 'dQw4w9WgXcQ' and d2.get('id2') == 'dQw4w9WgXcQ' and d2.get('id3') == 'abcdefghijk'
      and d2.get('id4') == 'ABCDEFGH12-' and d2.get('id5') == 'dQw4w9WgXcQ' and d2.get('id6') == 'dQw4w9WgXcQ'
      and d2.get('idBad') == '', str(d2)[:300])
check('quickjs: 조각 자막(3초) → 마침표(. ? !) 기준 완전한 한 문장 병합 — 2문장 + 1문장 = 3문장',
      d2.get('n') == 3
      and d2.get('s0') == {'s': 0, 'e': 6000, 'w': 'Never gonna give you up.', 'i': 0}
      and d2.get('s1') == {'s': 6000, 'e': 12000, 'w': 'Never gonna let you down!', 'i': 1}
      and d2.get('s2') == {'s': 12000, 'e': 16000, 'w': '질문 있나요?', 'i': 2}, str(d2)[:400])

# v259: 유튜브 학습은 개인 Gemini 키 필수 — 이 동작 검사들은 키를 연결한 상태로 돈다 (키 없음 차단은 v259 테스트가 검사)
ctx.eval("localStorage.setItem('gemini_key_v1', 'TEST_KEY_V259')")

# ---- ⑧-4 🎓 유튜브 학습 — 불러오기 → 재생 → 문장 끝 자동 정지 → 노트 저장 ----
d3 = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
__ytcapReply = { ok:true, videoId:'dQw4w9WgXcQ', title:'Test Video', lang:'en', kind:'', auto:false, dur:60,
  tracks:[{ lang:'en', kind:'', auto:false, name:'English' }],
  segs:[ { s:0, d:3000, t:'Never gonna' }, { s:3000, d:3000, t:'give you up.' },
         { s:6000, d:3000, t:'Never gonna let' }, { s:9000, d:3000, t:'you down!' } ] };
__out.open = Y.open('https://www.youtube.com/watch?v=dQw4w9WgXcQ');
JSON.stringify(__out);
''')
flush(ctx)
d3b = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
__out.modalShown = (__els['v223YtModal'].hidden === false);
__out.capCall = __ytcapCalls.length ? __ytcapCalls[__ytcapCalls.length - 1] : '';
__out.players = __players.length;
var P = __players[__players.length - 1];
__out.videoId = P ? P.videoId : '';
__out.autoplay = P ? P.playerVars.autoplay : null;
__out.played = P ? P.playCount : 0;
__out.sents = Y.state().sents.length;
__out.title = __els['v223YtTitle'].textContent;
__out.status = __els['v223YtStatus'].textContent;
__out.statusHidden = __els['v223YtStatus'].hidden;
__out.playFrom = Y.state().playFrom;
__out.cur = Y.state().cur;
__out.trBtn = __els['v223YtTrBtn'].textContent;
__out.trOn = Y.state().trOn;
JSON.stringify(__out);
''')
check('quickjs: 🎓 유튜브 학습 열기 — 모달 표시 · 워커 ?ytcap=dQw4w9WgXcQ&lang=ko 호출 · IFrame Player 생성(autoplay 1) · 재생 시작',
      d3.get('open') is True and d3b.get('modalShown') is True
      and 'ytcap=dQw4w9WgXcQ' in (d3b.get('capCall') or '') and 'lang=ko' in (d3b.get('capCall') or '')
      and d3b.get('players') == 1 and d3b.get('videoId') == 'dQw4w9WgXcQ' and d3b.get('autoplay') == 1
      and (d3b.get('played') or 0) >= 1, str(d3b)[:400])
check('quickjs: 자막 준비 — 문장 2개 · 제목 "🎓 Test Video" · 상태 "✅ 자막 2문장 …" · 번역 보기 기본 ON · playFrom 0',
      d3b.get('sents') == 2 and d3b.get('title') == '🎓 Test Video'
      and '2문장' in (d3b.get('status') or '') and d3b.get('statusHidden') is False
      and d3b.get('trOn') is True and d3b.get('trBtn') == '🌐 번역 ON' and d3b.get('playFrom') == 0, str(d3b)[:300])

d4 = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
var P = __players[__players.length - 1];
P.dur = 60;
/* 아직 문장 끝 전 — 계속 재생 */
P.time = 2.0; Y.tick();
__out.midPause = P.pauseCount; __out.midCur = Y.state().cur;
/* 광고 시뮬레이션: 영상 길이가 다르면(15초 광고) 무시 */
P.dur = 15; P.time = 6.5; Y.tick();
__out.adPause = P.pauseCount; __out.adCur = Y.state().cur;
/* 광고 끝 → 원래 길이 60 · 문장 0 끝(6.0초) 도달 */
P.dur = 60; P.time = 6.2; Y.tick();
__out.pause1 = P.pauseCount; __out.cur1 = Y.state().cur; __out.playFrom1 = Y.state().playFrom;
__out.orig = __els['v223YtOrig'].textContent;
__out.curBoxHidden = __els['v223YtCurBox'].hidden;
__out.notes = Y.notes();
__out.note0 = __out.notes[0] || null;
__out.notesRaw = __store['jb223_yt_notes_v1'];
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 문장 끝 자동 멈춤 — 재생 중(2초) 안 멈춤 · 광고 길이(15초)면 무시 · 60초 영상 6.2초 → pauseVideo() · cur 0 · 원문 표시',
      d4.get('midPause') == 0 and d4.get('midCur') == -1 and d4.get('adPause') == 0 and d4.get('adCur') == -1
      and d4.get('pause1') == 1 and d4.get('cur1') == 0 and d4.get('playFrom1') == -1
      and d4.get('orig') == '"Never gonna give you up."' and d4.get('curBoxHidden') is False, str(d4)[:400])
check('quickjs: 멈춘 문장을 문장 노트에 경량 저장 — {w, t, s, e, v, b:0} · localStorage jb223_yt_notes_v1',
      len(d4.get('notes') or []) == 1 and (d4.get('note0') or {}).get('w') == 'Never gonna give you up.'
      and (d4.get('note0') or {}).get('s') == 0 and (d4.get('note0') or {}).get('e') == 6000
      and (d4.get('note0') or {}).get('v') == 'dQw4w9WgXcQ' and (d4.get('note0') or {}).get('b') == 0
      and 'Never gonna give you up.' in (d4.get('notesRaw') or ''))
d4b = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
__out.notes = Y.notes();
__out.n0 = __out.notes[0] || null;
__out.raw = __store['jb223_yt_notes_v1'] || '';
__out.notesHtml = __els['v223YtNotes'].innerHTML;
__out.trans = (__els['v223YtTrans'] || {}).textContent || '';
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 문장 노트 저장 내용 — 원문·번역·start·end·videoId·bookmark · 노트 목록 HTML 에 구간 반복/🔊/⭐/✕ 버튼',
      (d4b.get('n0') or {}).get('w') == 'Never gonna give you up.' and (d4b.get('n0') or {}).get('s') == 0
      and (d4b.get('n0') or {}).get('e') == 6000 and (d4b.get('n0') or {}).get('v') == 'dQw4w9WgXcQ'
      and (d4b.get('n0') or {}).get('b') == 0 and 'Never gonna give you up.' in (d4b.get('raw') or '')
      and 'data-v223-yt-act="replay"' in (d4b.get('notesHtml') or '') and 'data-v223-yt-act="book"' in (d4b.get('notesHtml') or '')
      and 'data-v223-yt-act="del"' in (d4b.get('notesHtml') or ''), str(d4b)[:300])

# ---- ⑧-5 다음 문장 · 구간 반복 · TTS · 북마크 · 삭제 · 전체 비우기 ----
d5 = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
var P = __players[__players.length - 1];
__out.next = Y.next();
__out.seek = P.seeks[P.seeks.length - 1];
__out.curAfterNext = Y.state().cur;
__out.playFromAfterNext = Y.state().playFrom;
P.time = 12.2; Y.tick();
__out.pause2 = P.pauseCount; __out.cur2 = Y.state().cur;
__out.orig2 = __els['v223YtOrig'].textContent;
__out.notesN = Y.notes().length;
/* 🔊 발음 듣기 */
__speak2.length = 0;
__els['v223YtSpeakBtn']._l.click.forEach(function(f){ f({}); });
__out.spoken = __speak2.length ? __speak2[__speak2.length - 1] : null;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: ▶️ 다음 문장 — seekTo(6초) · cur 1 · playFrom 1 → 12.2초에서 다시 자동 정지 · 원문 "Never gonna let you down!" · 노트 2개',
      d5.get('next') is True and abs((d5.get('seek') or -1) - 6.0) < 1e-6 and d5.get('curAfterNext') == 1
      and d5.get('playFromAfterNext') == 1 and d5.get('pause2') == 2 and d5.get('cur2') == 1
      and d5.get('orig2') == '"Never gonna let you down!"' and d5.get('notesN') == 2, str(d5)[:400])
check('quickjs: 🔊 발음 듣기 — 원문을 자막 언어(en)로 TTS(speakText · duck:true)',
      bool(d5.get('spoken')) and (d5.get('spoken') or {}).get('t') == 'Never gonna let you down!'
      and (d5.get('spoken') or {}).get('lang') == 'en' and ((d5.get('spoken') or {}).get('o') or {}).get('duck') is True)

d6 = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
var P = __players[__players.length - 1];
/* 구간 반복 — 첫 노트 (0~6초) */
var notes = Y.notes();
__out.rep = Y.replayNote(notes[0]);
__out.replayState = Y.state().replay;
__out.seekRep = P.seeks[P.seeks.length - 1];
P.time = 3.0; Y.tick();
__out.midRepPause = P.pauseCount;
P.time = 6.3; Y.tick();
__out.endRepPause = P.pauseCount; __out.replayAfter = Y.state().replay;
/* 북마크 토글 (idx 0) */
var evBook = { target:{ getAttribute:function(k){ return k === 'data-v223-yt-act' ? 'book' : (k === 'data-v223-yt-i' ? '0' : null); }, parentNode:null } };
Y.notesClick(evBook);
__out.booked = Y.notes()[0].b;
Y.notesClick(evBook);
__out.unbooked = Y.notes()[0].b;
/* 삭제 (idx 1) */
var evDel = { target:{ getAttribute:function(k){ return k === 'data-v223-yt-act' ? 'del' : (k === 'data-v223-yt-i' ? '1' : null); }, parentNode:null } };
Y.notesClick(evDel);
__out.notesAfterDel = Y.notes().length;
/* 전체 비우기 */
__els['v223YtClearBtn']._l.click.forEach(function(f){ f({}); });
__out.notesAfterClear = Y.notes().length;
__out.emptyHtml = __els['v223YtNotes'].innerHTML;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 구간 반복 — 노트 누르면 그 구간(0~6초)만 seekTo(0) 재생 → 6.3초에 정지 (중간 3초는 안 멈춤)',
      d6.get('rep') is True and (d6.get('replayState') or {}).get('s') == 0 and (d6.get('replayState') or {}).get('e') == 6000
      and d6.get('seekRep') == 0 and (d6.get('midRepPause') or 0) < (d6.get('endRepPause') or 0)
      and d6.get('replayAfter') is None, str(d6)[:400])
check('quickjs: ⭐ 북마크 토글(0→1→0) · ✕ 개별 삭제(2→1) · 🗑️ 전체 비우기(1→0, 빈 노트 안내)',
      d6.get('booked') == 1 and d6.get('unbooked') == 0 and d6.get('notesAfterDel') == 1
      and d6.get('notesAfterClear') == 0 and '아직 기록이 없어요' in (d6.get('emptyHtml') or ''))

# ---- ⑧-6 공유 인텐트 → 확인 팝업 → 확인 시 모달 열고 자동 로드 ----
d7 = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
Y.close();
__out.closed = (__els['v223YtModal'].hidden === true);
__ytcapCalls.length = 0;
__out.share = window.jb223OnSharedUrl('제목 https://youtu.be/dQw4w9WgXcQ 여기서 봐');
__out.promptShown = (__els['v223YtSharePrompt'].hidden === false);
__out.promptTitle = __els['v223YtShareTitle'].textContent;
__out.promptYes = __els['v223YtShareYes'].textContent;
__out.promptNo = __els['v223YtShareNo'].textContent;
__out.modalBeforeOk = (__els['v223YtModal'].hidden === true);
__els['v223YtShareYes']._l.click.forEach(function(f){ f({}); });
__out.promptAfterOk = (__els['v223YtSharePrompt'].hidden === true);
JSON.stringify(__out);
''')
flush(ctx)
d7b = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
__out.modalAfterOk = (__els['v223YtModal'].hidden === false);
__out.capCalls = __ytcapCalls.length;
__out.players = __players.length;
__out.sents = Y.state().sents.length;
__out.played = __players[__players.length - 1].playCount;
JSON.stringify(__out);
''')
flush(ctx)
check('quickjs: 공유 인텐트 — window.jb223OnSharedUrl(url) → "🎓 이 영상을 학습할까요?" 팝업 · 취소/✅ 학습하기',
      d7.get('share') is True and d7.get('promptShown') is True and d7.get('promptTitle') == '🎓 이 영상을 학습할까요?'
      and d7.get('promptYes') == '✅ 학습하기' and d7.get('promptNo') == '취소' and d7.get('modalBeforeOk') is True)
check('quickjs: 팝업 확인 → 팝업 닫힘 · 모달 열림 · 자동 로드(?ytcap 호출) · 자동 재생',
      d7.get('promptAfterOk') is True and d7b.get('modalAfterOk') is True and (d7b.get('capCalls') or 0) >= 1
      and (d7b.get('sents') or 0) == 2 and (d7b.get('played') or 0) >= 2, str(d7b))

# ---- ⑧-7 번역 토글 OFF — 원어 자막만 · 자막 없는 영상 안내 ----
d8 = J(r'''
__out = {};
var J23 = window.jb223, Y = J23.yt;
__els['v223YtTrBtn']._l.click.forEach(function(f){ f({}); });
__out.trOff = Y.state().trOn;
__out.trBtnOff = __els['v223YtTrBtn'].textContent;
__out.transHidden = __els['v223YtTrans'].hidden;
__out.storedTr = __store['jb223_yt_tr_v1'];
__els['v223YtTrBtn']._l.click.forEach(function(f){ f({}); });
__out.trOn2 = Y.state().trOn;
__out.trBtnOn = __els['v223YtTrBtn'].textContent;
__out.storedTr2 = __store['jb223_yt_tr_v1'];
/* 자막 없는 영상 */
Y.close();
__ytcapReply = { ok:true, videoId:'noCapVideo1', title:'No Caption', lang:'', kind:'', auto:false, dur:30, tracks:[], segs:[], noCaption:true };
Y.open('noCapVideo1');
JSON.stringify(__out);
''')
flush(ctx)
d8b = J(r'''
__out = {};
var Y = window.jb223.yt;
__out.status = __els['v223YtStatus'].textContent;
__out.sents = Y.state().sents.length;
JSON.stringify(__out);
''')
check('quickjs: 🌐 번역 ON/OFF 토글 — OFF 면 번역 숨김 + 저장(jb223_yt_tr_v1="0") · 다시 ON',
      d8.get('trOff') is False and d8.get('trBtnOff') == '🌐 번역 OFF' and d8.get('transHidden') is True
      and d8.get('storedTr') == '0' and d8.get('trOn2') is True and d8.get('trBtnOn') == '🌐 번역 ON' and d8.get('storedTr2') == '1')
check('quickjs: 자막 없는 영상 → "자막이 없는 영상이에요" 안내 · 문장 0',
      d8b.get('status') == '자막이 없는 영상이에요' and d8b.get('sents') == 0)

# ---- ⑧-8 영어 UI — 새 라벨 한글 0건 ----
d9 = J(r'''
__out = {};
uiLang = 'en';
window.jb223.applyLang();
__out.labels = [
  window.jb215.t('liveDocent'), window.jb215.t('liveHintDocent'), window.jb215.t('liveToastDocent'),
  window.jb215.t('q_ytStudy'), window.jb215.t('q_allergyScan'), window.jb215.t('v223YtTitle'),
  window.jb215.t('v223YtTrOn'), window.jb215.t('v223YtTrOff'), window.jb215.t('v223YtNoCaption'),
  window.jb215.t('v223YtSpeakBtn'), window.jb215.t('v223YtNextBtn'), window.jb215.t('v223YtNotesHead'),
  window.jb215.t('v223YtShareAsk'), window.jb215.t('v223AlTitle'), window.jb215.t('v223AlDanger', { name:'Peanut' }),
  window.jb215.t('v223AlSafe'), window.jb215.t('v223AlCheck'), window.jb215.t('v223SosHold'),
  window.jb215.t('v223SosCautionTitle'), window.jb215.t('v223SosCautionTx')
];
__out.badge = __els['v223SosHoldBadge'].textContent;
__out.cautionTitle = __els['v223SosCautionTitle'].textContent;
__out.cautionTx = __els['v223SosCautionTx'].textContent;
__out.trBtn = __els['v223YtTrBtn'].textContent;
uiLang = 'ko'; window.jb223.applyLang();
__out.koBadge = __els['v223SosHoldBadge'].textContent;
__out.koTitle = __els['v223SosCautionTitle'].textContent;
JSON.stringify(__out);
''')
all9 = [x for x in (d9.get('labels') or []) if isinstance(x, str)] + [d9.get('badge') or '', d9.get('cautionTitle') or '', d9.get('cautionTx') or '', d9.get('trBtn') or '']
check('quickjs: 영어 UI — 도슨트·유튜브 학습·알레르기 스캔·SOS 배지/주의 문구 모두 영어(한글 0건) · 한국어 복원',
      all(x.strip() for x in all9) and not any(HANGUL.search(x) for x in all9)
      and d9.get('badge') == '⚠️ Hold: SOS' and d9.get('koBadge') == '⚠️ 꾹~ 주의'
      and d9.get('cautionTitle') == '⚠️ Please read this' and d9.get('koTitle') == '⚠️ 꼭 확인해 주세요', str([x[:20] for x in all9[:6]]))

# ---- ⑧-9 SOS 문구 7개 국어 실제 값 ----
d10 = J(r'''
__out = {};
var langs = ['ko','en','ja','zh','th','vi','es'];
__out.tx = {}; __out.ti = {}; __out.hd = {};
langs.forEach(function(lg){
  uiLang = lg; window.jb223.applyLang();
  __out.tx[lg] = __els['v223SosCautionTx'].textContent;
  __out.ti[lg] = __els['v223SosCautionTitle'].textContent;
  __out.hd[lg] = __els['v223SosHoldBadge'].textContent;
});
uiLang = 'ko'; window.jb223.applyLang();
JSON.stringify(__out);
''')
txs = d10.get('tx') or {}
hds = d10.get('hd') or {}
bad_tx = [lg for lg in NONKO if not txs.get(lg) or HANGUL.search(txs.get(lg) or '')]
check('quickjs: SOS 주의 문구 7개 국어 적용 — 한국어 원문 그대로 · 비한국어 한글 0건 · 꾹~ 주의 배지 7개 국어',
      (txs.get('ko') or '').startswith('⚠️ 위급한 상황에서는 즉시 현지 긴급번호(112·119·911 등)로 직접 전화해 주세요.') and not bad_tx
      and (hds.get('en') or '') == '⚠️ Hold: SOS' and (hds.get('ja') or '') == '⚠️ 長押し注意'
      and all((hds.get(lg) or '').strip() for lg in LANGS), str(bad_tx))

# ---- ⑧-10 🔒 여권 정보 강조 — 부채꼴 여권 아이템 남색·금빛 + 한 번에 보기 맨 위 여권 정보 열기 버튼 ----
check('🔒 여권 부채꼴 아이템 강조 CSS — data-v215-item="vault" 진한 남색(#1e3a8a) + 금빛(#fbbf24) 테두리/아이콘',
      '#v215FanItems .v215fanItem[data-v215-item="vault"]{background:linear-gradient(160deg,#1e3a8a 0%,#172554 100%) !important;' in html
      and 'border:2px solid #fbbf24 !important' in html
      and '#v215FanItems .v215fanItem[data-v215-item="vault"] .v215fanIco{filter:drop-shadow(0 0 4px rgba(251,191,36,.9))}' in html)
vam = cut('<div id="vaultAllModal" class="p168modal" hidden>', '</div>\n<!-- ==== /v169', html)
check('한 번에 보기(#vaultAllModal) 맨 위 v223PassportTopBtn — 남색·금빛 강조 버튼 · 여권 사본 섹션보다 앞',
      'id="v223PassportTopBtn"' in vam and 'class="v223ppbtn"' in vam
      and vam.find('id="v223PassportTopBtn"') < vam.find('id="allPassportSec"')
      and 'id="v223PassportTopTx">🔒 여권 정보 열기<' in vam and 'id="v223PassportTopSub"' in vam
      and '.v223ppbtn{display:flex;align-items:center;gap:10px;width:100%;box-sizing:border-box;margin:0 0 10px;padding:12px 14px;' in html
      and 'border-radius:16px;border:2px solid #fbbf24;background:linear-gradient(160deg,#1e3a8a 0%,#172554 100%);color:#fef3c7;' in html)
check('여권 강조 버튼 — 7개 국어(v223PpOpen·v223PpSub) · 클릭 → vaultOpen() (기존 지문/PIN 잠금 그대로)',
      "v223PpOpen:{ko:'🔒 여권 정보 열기'" in i_txt and 'v223PpSub:{' in i_txt
      and "on('v223PassportTopBtn', 'click', function(){ try{ if(typeof vaultOpen === 'function') return vaultOpen(); }catch(ePp){} return false; });" in html
      and 'function v223PassportPaint(){' in html and 'v223PassportPaint();' in cut('  function v223ApplyLang(){', '\n  }', html))

d11 = J(r"""
__out = {};
__out.has = !!(window.jb223 && window.jb223.passportPaint);
var __before = __vaultCalls.length;
var b = __els['v223PassportTopBtn'];
__out.btnHasClick = !!(b && b._l && b._l.click && b._l.click.length);
(b._l.click || []).forEach(function(f){ f({}); });
__out.vaultCalled = __vaultCalls.length > __before;
uiLang = 'en'; window.jb223.applyLang();
__out.enTitle = __els['v223PassportTopTx'].textContent;
__out.enSub = __els['v223PassportTopSub'].textContent;
uiLang = 'ko'; window.jb223.applyLang();
__out.koTitle = __els['v223PassportTopTx'].textContent;
JSON.stringify(__out);
""")
check('quickjs: 🔒 여권 강조 버튼 — 클릭하면 vaultOpen() · 영어 UI 라벨 한글 0건 · 한국어 복원',
      d11.get('has') is True and d11.get('btnHasClick') is True and d11.get('vaultCalled') is True
      and (d11.get('enTitle') or '') == '🔒 Open passport info' and (d11.get('enSub') or '') != ''
      and not HANGUL.search(d11.get('enTitle') or '') and not HANGUL.search(d11.get('enSub') or '')
      and d11.get('koTitle') == '🔒 여권 정보 열기', str(d11)[:300])

# ======================================================================
print('\n' + '=' * 74)
print('%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('실패 목록:')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('v223 모든 검사 통과 ✅')
