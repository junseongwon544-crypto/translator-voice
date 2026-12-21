# -*- coding: utf-8 -*-
"""v159 검사 — ✏️ 밑에서 올리는 낙서장(손글씨 번역 + 사진첩 저장) · 🎙️ 오프라인 녹음기.

준 요청(2026-12-16)
  ① "화면을 밑에서 위로 올리면 받아적을 수 있는 낙서장이 올라오도록 할까? ·
      요즘 종이 펜을 안 들고 다니니까 낙서장이랑 녹음기 넣자"
     → 화면 맨 아래 고정 손잡이 #bottomToolsBar · 위로 45px 밀면 #padModal 이 올라온다
  ② "밑에 붙어 있다가 올리면 올라오고 내리면 사라지게 · 저장도 할 수 있고"
     → .toolcard translateY(100%) → 0 슬라이드 · 머리(#padHead)·도구줄(#padTools)을
       아래로 45px 밀면 닫힌다 (캔버스 위에서는 닫히지 않는다!) · 📸 사진첩 저장
  ③ 낙서장 = 흰 캔버스(DPR 대응) · 색 3종(검정·빨강·파랑) · 굵기 2종 · 지우개 · 전체 지우기 ·
     🔍 쓴 글씨 번역(캔버스 → askAi kind:'pad' → 현재 도착어로 번역해 띄우고 읽어 줌)
  ④ 녹음기 = 앱 MainActivity.startVoiceRec/stopVoiceRec/listVoiceRecs/playVoiceRec/
     stopPlayVoiceRec/deleteVoiceRec (filesDir/voice_recs/rec_*.m4a · 오프라인) ·
     웹은 MediaRecorder 안전 처리 · #recModal 에 날짜·길이·▶️ 듣기·🗑️ 삭제

  python3 tests/pad_rec_v159.py [index.html 경로]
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
gradle = open(os.path.join(ROOT, 'android', 'app', 'build.gradle.kts'), encoding='utf-8').read()
kt = open(os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon',
                       'translatorvoice', 'MainActivity.kt'), encoding='utf-8').read()
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-30s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-30s %s' % (name, detail))


def block(a, b, start=0):
    i = html.find(a, start)
    if i < 0:
        return ''
    j = html.find(b, i)
    if j < 0:
        return ''
    return html[i:j + len(b)]


def func_src(src, name):
    i = src.find('function ' + name + '(')
    if i < 0:
        raise SystemExit('function 없음: ' + name)
    k = src.find('{', i)
    depth, j, in_str = 0, k, None
    while j < len(src):
        c = src[j]
        if in_str:
            if c == '\\':
                j += 2
                continue
            if c == in_str:
                in_str = None
        elif c in '\'"`':
            in_str = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
        j += 1
    raise SystemExit('unbalanced: ' + name)


CSS = block('<style>', '</style>')
BAR_MK = block('<div class="btools" id="bottomToolsBar">', '</div>')
PAD_MK = block('<div class="toolmodal" id="padModal" hidden>', '<!-- ==== /v159 ✏️ 낙서장 + 🎙️ 녹음기 ==== -->')
REC_MK = block('<div class="toolmodal" id="recModal" hidden>', '<!-- ==== /v159 ✏️ 낙서장 + 🎙️ 녹음기 ==== -->')
JSBLK = block('/* ==== v159 ✏️ 낙서장 + 🎙️ 녹음기 — tests/pad_rec_v159.py', '/* ==== /v159 낙서장 + 녹음기 ==== */')
PROMPT = func_src(html, 'aiTravelPhotoPrompt')
ASKAI = func_src(html, 'askAi')
BT_READY = block('var jbTaxiReady', '/* ==== /v158 taxi + gallery ==== */')

print('v159 검사 —', path)

# ======================================================================
# ① 맨 아래 손잡이 + 위로 밀어 열기
# ======================================================================
print('\n[① 맨 아래 손잡이 · 위로 밀어 열기]')
check('mk_bar', 'id="bottomToolsBar"' in html and 'class="btools"' in BAR_MK, '#bottomToolsBar')
check('mk_bar_fixed', '.btools{position:fixed' in CSS and 'bottom:0' in block('.btools{', '}'),
      '화면 맨 아래 고정')
check('mk_bar_spacer', 'calc(34px + env(safe-area-inset-bottom))' in block('.btools{', '}')
      and '.pad{height:calc(34px + env(safe-area-inset-bottom))}' in CSS,
      '높이가 기존 .pad 여백과 같아 본문을 가리지 않는다')
check('mk_handle_pad', 'id="padHandle"' in BAR_MK and '>✏️ 낙서장</button>' in BAR_MK, '✏️ 낙서장 손잡이')
check('mk_handle_rec', 'id="recHandle"' in BAR_MK and '>🎙️ 녹음기</button>' in BAR_MK, '🎙️ 녹음기 손잡이')
check('js_swipe_min', 'var V159_SWIPE_MIN = 45;' in JSBLK, '위/아래 45px')
check('js_swipe_ok', 'function v159SwipeOk(dx, dy, dir){' in JSBLK
      and 'if(ay < V159_SWIPE_MIN) return false;' in JSBLK, '45px 미만은 제스처가 아니다')
check('js_swipe_vertical', 'if(ax > ay * 0.9) return false;' in JSBLK, '세로로 확실히 밀어야 한다')
check('js_up_begin', 'function padUpBegin(ev){' in JSBLK and "v159InEl(ev.target, 'bottomToolsBar')" in JSBLK,
      '손잡이 위에서 시작한 터치')
check('js_up_end', 'function padUpEnd(ev){' in JSBLK and "v159SwipeOk(x - padUpX, y - padUpY, 'up')" in JSBLK,
      '위로 밀면 padOpen')
check('js_up_pageend', 'function v159PageAtEnd(){' in JSBLK and '(sh - (st + vh)) <= 28' in JSBLK,
      '맨 아래 끝까지 스크롤했을 때만 (본문 스크롤 방해 금지)')
check('js_up_near', 'nearBottom = vh > 0 && (vh - y) <= 150;' in JSBLK, '화면 아래 150px 안')
check('js_up_modal_guard', "typeof aiSwipeModalOpen === 'function' && aiSwipeModalOpen()" in JSBLK,
      '다른 창이 열려 있으면 무시')
check('js_bar_events', "bar.addEventListener('touchstart', padUpBegin" in JSBLK
      and "bar.addEventListener('touchend', padUpEnd" in JSBLK, '손잡이 터치 연결')
check('js_click_open', "v159El('padHandle').addEventListener('click'" in JSBLK
      and 'padOpen()' in JSBLK, '눌러도 열린다')
check('css_slide_up', 'transform:translateY(100%)' in block('.toolcard{', '}')
      and '.toolmodal.on .toolcard{transform:translateY(0)}' in CSS, '아래에서 스르륵 올라온다')
check('js_open_on', 'm.classList.add(\'on\')' in func_src(html, 'padOpen'), '한 프레임 뒤 .on')

# ======================================================================
# ② 낙서장 — 캔버스 그리기 · 색 · 굵기 · 지우개 · 전체 지우기
# ======================================================================
print('\n[② 낙서장 캔버스]')
check('mk_pad_modal', 'id="padModal"' in html and 'id="padCard"' in PAD_MK, '#padModal')
check('mk_canvas', '<canvas id="padCanvas"></canvas>' in PAD_MK, '#padCanvas')
check('mk_head', 'id="padHead"' in PAD_MK and 'id="padTools"' in PAD_MK, '머리 · 도구줄')
check('mk_close', 'id="padCloseBtn">✕ 닫기</button>' in PAD_MK, '✕ 닫기')
for i, ink in enumerate(('#111111', '#E11D48', '#2563EB')):
    check('mk_ink%d' % i, 'id="padInk%d"' % i in PAD_MK and 'data-ink="%s"' % ink in PAD_MK, ink)
check('mk_w3_w8', 'id="padW3" data-w="3"' in PAD_MK and 'id="padW8" data-w="8"' in PAD_MK,
      '가는 펜 · 굵은 펜')
check('mk_eraser', 'id="padEraseBtn">🧽 지우개</button>' in PAD_MK, '지우개')
check('mk_clear', 'id="padClearBtn">🗑️ 전체 지우기</button>' in PAD_MK, '전체 지우기')
check('mk_tr', 'id="padTrBtn">🔍 쓴 글씨 번역</button>' in PAD_MK, '🔍 쓴 글씨 번역')
check('mk_save', 'id="padSaveBtn">📸 사진첩 저장</button>' in PAD_MK, '📸 사진첩 저장')
check('mk_result', 'id="padResult"' in PAD_MK, '번역 결과 자리')
check('css_white_board', '#padCanvas{display:block;width:100%;height:100%;background:#fff' in CSS,
      '깔끔한 흰 바탕')
check('css_touch_none', 'touch-action:none' in block('.padcanvaswrap{', '}') or
      'touch-action:none' in block('#padCanvas{', '}'), '그릴 때 화면이 흔들리지 않게')
check('js_dpr', 'dpr = Number(window.devicePixelRatio) || 1;' in func_src(html, 'padFit')
      and 'ctx.setTransform(dpr, 0, 0, dpr, 0, 0)' in func_src(html, 'padFit'), 'DPR 대응 선명도')
check('js_keep_drawing', 'if(pw === padW && ph === padH && padW > 0) return false;' in func_src(html, 'padFit')
      and 'cv.toDataURL(\'image/png\')' in func_src(html, 'padFit'), '크기가 같으면 그림 유지')
check('js_smooth', 'ctx.quadraticCurveTo(padLast.x, padLast.y, mx, my)' in func_src(html, 'padMove'),
      '중간점 곡선으로 부드럽게')
check('js_round_cap', "ctx.lineCap = 'round'; ctx.lineJoin = 'round';" in func_src(html, 'padFit'),
      '둥근 펜 끝')
check('js_dot', 'ctx.arc(p.x, p.y, st.width / 2, 0, Math.PI * 2)' in func_src(html, 'padBegin'),
      '톡 찍어도 점이 보인다')
check('js_inks', "var PAD_INKS = ['#111111', '#E11D48', '#2563EB'];" in JSBLK, '색 3종')
check('js_ink_pick', 'function padSetInk(hex){' in JSBLK and 'if(!hit) return false;' in JSBLK
      and 'padErase = false;' in JSBLK, '색을 고르면 지우개가 꺼진다')
check('js_width_pick', "if(w !== 3 && w !== 8) return false;" in JSBLK, '굵기 2종만')
check('js_eraser_white', "ink: padErase ? '#FFFFFF' : padInk" in JSBLK
      and 'width: padWidth * (padErase ? 4 : 1)' in JSBLK, '지우개 = 흰색 굵은 펜')
check('js_clear', 'function padClear(){' in func_src(html, 'padClear') is not None
      and "ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 0, w, h);" in func_src(html, 'padClear'),
      '전체 지우기 = 흰색으로 채우기')
check('js_clear_result', 'padHideResult();' in func_src(html, 'padClear'), '지우면 번역 결과도 지운다')
check('js_tool_paint', 'function padPaintTools(){' in JSBLK and "ib.classList.add('on')" in JSBLK,
      '도구 켜짐 표시')
check('js_canvas_events', "cv.addEventListener('touchstart'" in JSBLK and "cv.addEventListener('touchmove'" in JSBLK
      and "cv.addEventListener('touchend'" in JSBLK, '손가락 그리기')
check('js_canvas_mouse', "cv.addEventListener('mousedown'" in JSBLK and "cv.addEventListener('mousemove'" in JSBLK,
      '마우스도 그린다')
check('js_exposed', 'window.jbPad = { open: padOpen, close: padClose' in JSBLK, 'window.jbPad')

# ======================================================================
# ③ 🔍 쓴 글씨 번역 (askAi kind:'pad') · 📸 사진첩 저장
# ======================================================================
print('\n[③ 쓴 글씨 번역 · 사진첩 저장]')
check('js_tr_fn', 'function padTranslate(){' in JSBLK, 'padTranslate')
check('js_tr_guard', "if(!b64){ toast('낙서장에 먼저 써 주세요'); return false; }" in JSBLK, '빈 낙서장 안내')
check('js_tr_key', 'aiHasKey' in func_src(html, 'padTranslate') and 'aiShowSettings' in func_src(html, 'padTranslate'),
      '키가 없으면 연결 안내')
check('js_tr_b64', 'aiPhotoB64 = b64;' in func_src(html, 'padTranslate'), '캔버스를 AI 사진칸에 넣는다')
check('js_tr_askai', "askAi('', { photo: true, kind: 'pad'," in JSBLK, "askAi(..., { photo:true, kind:'pad' })")
check('js_tr_ontext', 'onText: function(t){' in JSBLK and 'padResultShow(' in JSBLK, '답을 #padResult 에 띄운다')
check('js_tr_onfail', 'onFail: function(err){' in JSBLK, '실패도 낙서장에 알린다')
check('js_tr_scale', 'function padScaledUrl(maxSide){' in JSBLK and 'var V159_PAD_MAX = 1000;' in JSBLK,
      'AI 로 보낼 때 긴 변 1000px 로 줄인다')
check('js_tr_read', "onText: function(t){ var s = String(t == null ? '' : t).trim(); padResultShow(padDisplayText(s)" in JSBLK,
      '읽은 글을 우리말 이름표로 띄운다')
check('js_tr_target', 'speakLang: padTargetLang()' in JSBLK and 'speakOf: padSpeechOf' in JSBLK,
      '현재 도착어로 번역하고 번역문만 읽는다')
check('js_tr_display', "function padDisplayText(txt){" in JSBLK and "'$1쓴 글:'" in JSBLK
      and "'$1뜻:'" in JSBLK, 'READ → 쓴 글 · MEANING → 뜻')
check('js_tr_speech', "function padSpeechOf(txt){" in JSBLK and 'MEANING|NOTE' in JSBLK,
      '읽기는 MEANING·NOTE 만')
check('js_tr_lang', "function padTargetLang(){" in JSBLK and "typeof effectiveForeign === 'function'" in JSBLK,
      'tl 이 auto 면 지금 나라 말')
check('prompt_read_meaning', 'READ:' in PROMPT and 'MEANING:' in PROMPT and 'NOTE:' in PROMPT,
      'AI 답을 READ · MEANING · NOTE 형식으로 받는다')
check('prompt_pad', "if(kind === 'pad'){" in PROMPT, '낙서장 전용 프롬프트')
check('prompt_hand', 'handwritten note' in PROMPT and 'translate it into ' in PROMPT,
      '손글씨를 읽고 도착어로 번역')
check('prompt_lang', "' You read handwriting'" in PROMPT or 'Read every letter, number and symbol written by hand' in PROMPT,
      '현재 도착어 이름을 넣는다')
check('prompt_no_md', 'never use markdown symbols' in PROMPT, '읽어 주므로 마크다운 금지')
check('askai_ontext', "if(typeof o.onText === 'function'){ try{ o.onText(cleanAns); }catch(eOn){} }" in ASKAI,
      'askAi 가 답을 낙서장에도 보낸다')
check('askai_onfail', "if(typeof o.onFail === 'function'){ try{ o.onFail(aiErrorText(err)); }catch(eOn2){} }" in ASKAI,
      'askAi 가 실패를 낙서장에도 알린다')
check('askai_no_photo_full', ASKAI.count("o.kind !== 'pad'") == 2, '낙서장은 사진 전체화면 지도 버튼을 건드리지 않는다')
check('js_save_bridge', "typeof AND !== 'undefined' && AND && typeof AND.savePngToGallery === 'function'" in JSBLK,
      '앱이면 AND.savePngToGallery')
check('js_save_web', "a.download = name;" in JSBLK and "a.click();" in JSBLK, '웹은 <a download>')
check('js_save_name', "return 'JuneBee-note-' + padStamp() + '.png';" in JSBLK, 'JuneBee-note-*.png')
check('js_save_toast', '사진첩(JuneBee)에 낙서장을 저장했어요' in JSBLK, '저장 안내 문구')

# ======================================================================
# ④ 아래로 밀어 닫기 (캔버스에서는 닫히지 않는다)
# ======================================================================
print('\n[④ 아래로 밀어 닫기]')
check('js_down_begin', 'function padDownBegin(ev){' in JSBLK, 'padDownBegin')
check('js_down_canvas_block', "if(v159InEl(ev.target, 'padCanvas')) return false;" in JSBLK,
      '캔버스 위에서는 닫히지 않는다 (그리다가 손이 미끄러져도)')
check('js_down_zones', "if(!v159InEl(ev.target, 'padHead') && !v159InEl(ev.target, 'padTools')) return false;" in JSBLK,
      '머리·도구줄에서만')
check('js_down_end', "if(!v159SwipeOk(x - padDnX, y - padDnY, 'down')) return false;" in JSBLK
      and 'return padClose();' in JSBLK, '아래로 45px → padClose')
check('js_down_events', "v159El('padHead').addEventListener('touchstart', padDownBegin" in JSBLK
      and "v159El('padTools').addEventListener('touchend', padDownEnd" in JSBLK, '머리·도구줄 터치 연결')
check('js_close_slide', "m.classList.remove('on')" in func_src(html, 'padClose')
      and 'setTimeout(hide, 300)' in func_src(html, 'padClose'), '스르륵 내려간 뒤 hidden')
check('js_close_speech', "v157MuteSpeech('padClose')" in func_src(html, 'padClose'), '닫으면 읽던 목소리도 멈춘다')

# ======================================================================
# ⑤ 앱 다리 (Kotlin) — 오프라인 녹음
# ======================================================================
print('\n[⑤ 앱 다리 · MainActivity.kt]')
for fn, sig in (
    ('startVoiceRec', 'fun startVoiceRec(): String'),
    ('stopVoiceRec', 'fun stopVoiceRec(): String'),
    ('listVoiceRecs', 'fun listVoiceRecs(): String'),
    ('playVoiceRec', 'fun playVoiceRec(name: String?): String'),
    ('stopPlayVoiceRec', 'fun stopPlayVoiceRec(): String'),
    ('deleteVoiceRec', 'fun deleteVoiceRec(name: String?): Boolean'),
):
    check('kt_' + fn, sig in kt, sig)
    i = kt.find(sig)
    head = kt[max(0, i - 120):i]
    check('kt_@js_' + fn, '@JavascriptInterface' in head, '@JavascriptInterface')
check('kt_dir', 'File(filesDir, "voice_recs")' in kt, 'filesDir/voice_recs')
check('kt_name', '"rec_$stamp.m4a"' in kt and 'SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US)' in kt,
      'rec_YYYYMMDD_HHmmss.m4a')
check('kt_recorder', 'MediaRecorder.AudioSource.MIC' in kt and 'MediaRecorder.OutputFormat.MPEG_4' in kt
      and 'MediaRecorder.AudioEncoder.AAC' in kt, 'MediaRecorder · MPEG_4 · AAC')
check('kt_start_stop', 'r.prepare()' in kt and 'r.start()' in kt and 'r.stop()' in kt, 'prepare → start → stop')
check('kt_api31', 'if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) MediaRecorder(this) else MediaRecorder()' in kt,
      'API 31+ 는 MediaRecorder(Context)')
check('kt_perm', 'checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED' in kt
      and 'ui.post { askMicIfNeeded() }' in kt, '마이크 권한 확인·요청')
check('kt_stop_tts', 'speakStopSeq.incrementAndGet()' in kt and 'tts?.stop()' in kt, '녹음 전 TTS 정지')
check('kt_stop_sr', 'speech?.cancel()' in kt and 'destroyRecognizer()' in kt, '녹음 전 음성인식기 정지')
check('kt_busy', 'if (rec != null) return recErr("busy")' in kt, '이미 녹음 중이면 busy')
check('kt_duration', 'MediaMetadataRetriever()' in kt and 'METADATA_KEY_DURATION' in kt, '길이는 MediaMetadataRetriever')
check('kt_json', 'JSONObject().put("ok", true)' in kt and 'put("durationMs", dur)' in kt, 'JSON 반환')
check('kt_list', 'sortedByDescending { it.lastModified() }' in kt and 'put("mtime", f.lastModified())' in kt,
      '목록은 최근 순 · mtime')
check('kt_player', 'MediaPlayer()' in kt and 'USAGE_MEDIA' in kt and 'p.prepare()' in kt and 'p.start()' in kt,
      'MediaPlayer 재생')
check('kt_player_stop', 'private fun stopRecPlayer()' in kt and 'p.release()' in kt, '재생 정지·해제')
check('kt_delete', 'private fun deleteRecNow(nameIn: String?): Boolean' in kt and 'f.delete()' in kt, '파일 삭제')
check('kt_safe_name', 'private fun safeRecName(nameIn: String?): String?' in kt
      and 'n.contains("..")' in kt and 'Regex("^[A-Za-z0-9._-]+$")' in kt, '폴더 밖 이름 차단')
check('kt_ui_thread', 'private fun onUiBlocking(timeoutMs: Long, block: () -> String): String' in kt
      and 'Looper.myLooper() == Looper.getMainLooper()' in kt, 'MediaRecorder 는 화면 스레드에서')
check('kt_ondestroy', 'v159: 🎙️ 녹음 중에 창이 닫히면' in kt and 'stopRecPlayer()' in kt, '창 닫힐 때 정리')
check('kt_imports', 'import android.media.MediaRecorder' in kt and 'import android.media.MediaPlayer' in kt
      and 'import android.media.MediaMetadataRetriever' in kt, '필요한 import')
check('kt_js_bridge', 'Native.startVoiceRec = ' in html and 'Native.playVoiceRec = ' in html
      and 'Native.deleteVoiceRec = ' in html, '페이지에 다리 노출')
check('kt_js_guard', 'var jbRecReady = !!(B && typeof B.startVoiceRec' in html, '옛 앱이면 null')
check('kt_js_poly', 'function jbStartVoiceRec(' in html and 'function jbListVoiceRecs(' in html, '다리 함수들')

# ======================================================================
# ⑥ 녹음기 화면
# ======================================================================
print('\n[⑥ 녹음기 화면]')
check('mk_rec_modal', 'id="recModal"' in html and 'id="recCard"' in REC_MK, '#recModal')
check('mk_rec_big', 'id="recBigBtn"' in REC_MK and 'id="recBigLabel">🔴 녹음 시작</span>' in REC_MK, '🔴 녹음 시작')
check('mk_rec_time', 'id="recTime">00:00</div>' in REC_MK, '00:00 시간')
check('mk_rec_pulse', 'id="recPulse" hidden' in REC_MK, '펄스 표시')
check('mk_rec_list', 'id="recList"' in REC_MK and '저장된 녹음' in REC_MK, '저장된 녹음 목록')
check('mk_rec_hint', '인터넷·유심 없이도 그대로 남아 있어요' in REC_MK, '오프라인 안내')
check('js_rec_toggle', 'function recToggle(){ return recOn ? recStop() : recStart(); }' in JSBLK, '시작/멈춤 한 버튼')
check('js_rec_label', "lab.textContent = recOn ? '⏹️ 녹음 멈춤' : '🔴 녹음 시작';" in JSBLK, '버튼 글자 바뀜')
check('js_rec_timer', 'recTimer = setInterval(recPaintTime, 250);' in JSBLK, '실시간 녹음 시간')
check('js_rec_fmt', 'function recFmt(ms){' in JSBLK and "return ('0' + String(m)).slice(-2) + ':' + ('0' + String(s)).slice(-2);" in JSBLK,
      '00:00 형식')
check('js_rec_bridge_start', 'String(b.startVoiceRec() || \'\')' in JSBLK, 'AND.startVoiceRec')
check('js_rec_bridge_stop', 'String(b.stopVoiceRec() || \'\')' in JSBLK, 'AND.stopVoiceRec')
check('js_rec_list_bridge', 'String(b.listVoiceRecs() || \'[]\')' in JSBLK, 'AND.listVoiceRecs')
check('js_rec_play_bridge', 'String(b.playVoiceRec(n) || \'\')' in JSBLK, 'AND.playVoiceRec')
check('js_rec_stop_play', 'b.stopPlayVoiceRec()' in JSBLK, 'AND.stopPlayVoiceRec')
check('js_rec_delete_bridge', '!!b.deleteVoiceRec(n)' in JSBLK, 'AND.deleteVoiceRec')
check('js_rec_row', 'data-recplay=' in JSBLK and '▶️ 듣기' in JSBLK, '▶️ 듣기')
check('js_rec_row_stop', "'⏹️ 정지' : '▶️ 듣기'" in JSBLK, '듣는 중에는 ⏹️ 정지')
check('js_rec_row_del', 'data-recdel=' in JSBLK and '🗑️ 삭제' in JSBLK, '🗑️ 삭제')
check('js_rec_row_meta', 'recStampLabel(d.mtime)' in JSBLK and 'recFmt(d.durationMs)' in JSBLK
      and 'recSize(d.size)' in JSBLK, '날짜 · 길이 · 크기')
check('js_rec_confirm', "confirm('이 녹음을 지울까요? 되돌릴 수 없어요.')" in JSBLK, '지우기 전에 한 번 확인')
check('js_rec_empty', '아직 저장된 녹음이 없어요' in JSBLK, '빈 목록 안내')
check('js_rec_web', 'function recStartWeb(){' in JSBLK and 'new window.MediaRecorder(stream)' in JSBLK, '웹 MediaRecorder')
check('js_rec_web_guard', "toast('녹음 저장은 June bee 앱에서 돼요 · 웹에서는 브라우저 녹음만 돼요');" in JSBLK,
      '웹에서는 안전 안내')
check('js_rec_web_stop', 'function recStopWeb(ms){' in JSBLK, '웹 녹음 멈춤')
check('js_rec_perm_toast', "if(why.indexOf('perm') >= 0){ toast(v164T('micPermission', '마이크 권한을 허용해 주세요')); return false; }" in JSBLK,
      '권한 거부 안내')
check('js_rec_keep', '// 창을 닫아도 녹음은 계속된다' in JSBLK, '창을 닫아도 녹음은 계속')
check('js_rec_exposed', 'window.jbRec = { open: recOpen' in JSBLK, 'window.jbRec')
check('css_rec_big', '.recbig.recording{background:#16181D' in CSS, '녹음 중에는 버튼이 어두워진다')
check('css_pulse', '@keyframes recPulse' in CSS, '펄스 애니메이션')

# ======================================================================
# ⑦ 실행 검사 (quickjs)
# ======================================================================
print('\n[⑦ 실행 검사]')
HARNESS = r'''
var __els = {}, __calls = [], __toasts = [], __ctx = null;
function noop(){}
function ctxSpy(){
  var o = { calls: [], strokeStyle:'', fillStyle:'', lineWidth:0, lineCap:'', lineJoin:'', font:'' };
  ['fillRect','fillText','beginPath','moveTo','lineTo','stroke','arc','fill','quadraticCurveTo','setTransform','drawImage']
    .forEach(function(k){
      o[k] = function(a, b, c, d){
        o.calls.push({ k:k, stroke:o.strokeStyle, fill:o.fillStyle, w:o.lineWidth, a:a, b:b });
      };
    });
  return o;
}
function mkEl(id, tag){
  var e = { id:id, tagName:tag || 'DIV', innerHTML:'', textContent:'', hidden:false, className:'',
            style:{}, parentNode:null, attrs:{},
            classList:{ _s:{},
              add:function(c){ this._s[c] = 1; },
              remove:function(c){ delete this._s[c]; },
              contains:function(c){ return !!this._s[c]; } },
            addEventListener:function(ev, fn){ (e._ev = e._ev || {})[ev] = fn; },
            setAttribute:function(k, v){ e.attrs[k] = String(v); },
            getAttribute:function(k){ return (k in e.attrs) ? e.attrs[k] : null; },
            appendChild:function(n){ if(n) n.parentNode = e; return n; },
            removeChild:function(n){ if(n) n.parentNode = null; return n; },
            click:function(){ e.clicked = true; },
            getBoundingClientRect:function(){ return { left:0, top:0, width:360, height:500 }; } };
  __els[id] = e;
  return e;
}
var __cv = mkEl('padCanvas', 'CANVAS');
__ctx = ctxSpy();
__cv.clientWidth = 360;
__cv.clientHeight = 500;
__cv.width = 0;
__cv.height = 0;
__cv.getContext = function(){ return __ctx; };
__cv.toDataURL = function(){ return 'data:image/png;base64,AAAA'; };
['bottomToolsBar','padModal','padCard','padHead','padTools','padWrap','padResult','padCloseBtn','padHandle',
 'padInk0','padInk1','padInk2','padW3','padW8','padEraseBtn','padClearBtn','padTrBtn','padSaveBtn',
 'recModal','recCard','recHead','recCloseBtn','recHandle','recBigBtn','recBigLabel','recTime','recPulse',
 'recList','recCount','recHint'].forEach(function(id){ mkEl(id); });
__els.padTools.parentNode = __els.padCard;
__els.padHead.parentNode = __els.padCard;
__els.padModal.hidden = true;      // 마크업과 같이 처음에는 닫혀 있다
__els.recModal.hidden = true;
var document = {
  body: { classList:{ _s:{}, add:function(c){ this._s[c]=1; }, remove:function(c){ delete this._s[c]; } },
          appendChild:function(n){ if(n) n.parentNode = document.body; return n; },
          removeChild:function(n){ if(n) n.parentNode = null; return n; } },
  documentElement: { scrollHeight: 800, scrollTop: 0 },
  scrollingElement: { scrollHeight: 800, scrollTop: 0 },
  getElementById: function(id){ return __els[id] || null; },
  createElement: function(tag){
    if(tag === 'canvas'){
      var c = ctxSpy();
      return { width:0, height:0, getContext:function(){ return c; },
               toDataURL:function(){ return 'data:image/png;base64,SMALL'; } };
    }
    return { style:{}, setAttribute:noop, appendChild:noop, addEventListener:noop,
             click:function(){ __calls.push(['download']); }, parentNode:null, download:'', href:'', rel:'' };
  },
  addEventListener: function(ev, fn){ (document._ev = document._ev || {})[ev] = fn; }
};
var window = {
  innerHeight: 800,
  devicePixelRatio: 3,
  MediaRecorder: null,
  addEventListener: function(){},
  dispatchEvent: function(){}
};
function requestAnimationFrame(fn){ fn(); return 1; }
function setTimeout(fn, ms){ fn(); return 1; }
function setInterval(fn, ms){ return 1; }
function clearInterval(){}
function clearTimeout(){}
function toast(m){ __toasts.push(String(m)); }
var localStorage = { _d:{}, getItem:function(k){ return (k in this._d) ? this._d[k] : null; },
  setItem:function(k,v){ this._d[k] = String(v); }, removeItem:function(k){ delete this._d[k]; } };
function aiSwipeModalOpen(){ return false; }
var tl = 'th';
function effectiveForeign(){ return 'th'; }
function langDisplayName(c, t){
  var m = { ko:'Korean', th:'Thai', en:'English', ja:'Japanese' };
  return m[String(c)] || 'English';
}
function v157MuteSpeech(){ __calls.push(['mute']); }
function aiHasKey(){ return true; }
function aiLocked(){ return false; }
function aiConnectOpen(){ __calls.push(['connect']); }
function aiShowSettings(){ __calls.push(['settings']); }
var aiPhotoB64 = '';
function askAi(q, o){
  __calls.push(['askAi', String(q), (o && o.kind) || '', !!aiPhotoB64, String((o && o.speakLang) || '')]);
  if(o && typeof o.onText === 'function') o.onText('READ: 오늘 7시 2명\nMEANING: วันนี้ 19:00 น. 2 คน');
}
var AND = null;
var r = {}; function t(k, v){ r[k] = v; }
'''

JS = '\n'.join([HARNESS, JSBLK, r'''
/* ---- 색·굵기·지우개 ---- */
t('ink0', padState().ink);
t('ink_ok', padSetInk('#E11D48'));
t('ink1', padState().ink);
t('ink_bad', padSetInk('#123456'));
t('ink_keep', padState().ink);
t('w_ok', padSetWidth(8));
t('w_bad', padSetWidth(5));
t('w_now', padState().width);

/* ---- 그리기 (빨강 · 굵은 펜) ---- */
__ctx.calls = [];
padBegin({ touches:[{ clientX:30, clientY:40 }] });
padMove({ touches:[{ clientX:60, clientY:70 }] });
padEnd({ changedTouches:[{ clientX:90, clientY:100 }] });
t('draw_strokes', JSON.stringify(__ctx.calls.filter(function(c){ return c.k === 'stroke'; })));
t('draw_curve', __ctx.calls.filter(function(c){ return c.k === 'quadraticCurveTo'; }).length);

/* ---- 지우개 = 흰색 4배 굵기 ---- */
t('erase_on', padEraseToggle());
t('erase_state', padState().erase);
__ctx.calls = [];
padBegin({ touches:[{ clientX:10, clientY:10 }] });
padEnd({ changedTouches:[{ clientX:11, clientY:11 }] });
t('erase_stroke', JSON.stringify(__ctx.calls.filter(function(c){ return c.k === 'stroke'; })));
t('erase_off', padEraseToggle());

/* ---- 전체 지우기 ---- */
__ctx.calls = [];
padResultShow('지워질 글');
t('clear_ret', padClear());
t('clear_fill', JSON.stringify(__ctx.calls.filter(function(c){ return c.k === 'fillRect'; })));
t('clear_hidden', __els.padResult.hidden);

/* ---- 열기: 손잡이에서 위로 60px ---- */
__els.padHandle.parentNode = __els.bottomToolsBar;
t('up_small', padUpBegin({ touches:[{ clientX:180, clientY:770 }], target:__els.padHandle })
  && padUpEnd({ changedTouches:[{ clientX:180, clientY:760 }] }));
t('open_before', padIsOpen());
t('up_ok', padUpBegin({ touches:[{ clientX:180, clientY:780 }], target:__els.padHandle }));
t('up_end', padUpEnd({ changedTouches:[{ clientX:182, clientY:700 }] }));
t('open_after', padIsOpen());
t('open_class', __els.padModal.classList.contains('on'));
t('open_hidden', __els.padModal.hidden);
t('open_size', __cv.width + 'x' + __cv.height);

/* ---- 닫기: 캔버스에서는 안 닫힌다 ---- */
t('dn_canvas', padDownBegin({ touches:[{ clientX:100, clientY:200 }], target:__cv }));
t('dn_still_open', padIsOpen());
t('dn_head_small', padDownBegin({ touches:[{ clientX:100, clientY:20 }], target:__els.padHead })
  && padDownEnd({ changedTouches:[{ clientX:100, clientY:40 }] }));
t('dn_head_ok', padDownBegin({ touches:[{ clientX:100, clientY:20 }], target:__els.padHead }));
t('dn_end', padDownEnd({ changedTouches:[{ clientX:104, clientY:90 }] }));
t('dn_closed', padIsOpen());
t('dn_hidden', __els.padModal.hidden);
t('dn_class', __els.padModal.classList.contains('on'));

/* ---- 본문 맨 아래에서만 위로 밀기 ---- */
document.scrollingElement.scrollHeight = 1600;
t('page_off_end', padUpBegin({ touches:[{ clientX:100, clientY:780 }], target:document.body }));
document.scrollingElement.scrollHeight = 812;
t('page_at_end', padUpBegin({ touches:[{ clientX:100, clientY:780 }], target:document.body }));

/* ---- 🔍 쓴 글씨 번역 ---- */
t('disp', padDisplayText('READ: 오늘 7시\nMEANING: วันนี้ 19:00 น.\nNOTE: 2명'));
t('spk', padSpeechOf('READ: 오늘 7시\nMEANING: วันนี้ 19:00 น.\nNOTE: 2명'));
t('spk_plain', padSpeechOf('READ: 그냥 쓴 글'));
t('tlang', padTargetLang());
__calls = [];
t('tr_ret', padTranslate());
t('tr_calls', JSON.stringify(__calls));
t('tr_b64', aiPhotoB64);
t('tr_result', __els.padResult.textContent);
t('tr_hidden', __els.padResult.hidden);

/* ---- 📸 사진첩 저장 (앱 다리 / 웹) ---- */
__calls = [];
t('save_web', padSave());
t('save_calls_web', JSON.stringify(__calls));
AND = { savePngToGallery: function(u, n){ __calls.push(['savePngToGallery', String(u), String(n)]); return 'ok:content://media/1'; } };
__calls = [];
t('save_app', padSave());
t('save_calls_app', JSON.stringify(__calls));

/* ---- 🎙️ 녹음기 (앱 다리) ---- */
var files = [{ name:'rec_20261216_051200.m4a', size:20480, durationMs:65000, mtime:1765900000000 },
             { name:'rec_20261215_220000.m4a', size:4096, durationMs:7000, mtime:1765800000000 }];
var recCalls = [];
AND = {
  startVoiceRec: function(){ recCalls.push(['start']); return '{"ok":true,"name":"rec_20261216_051200.m4a"}'; },
  stopVoiceRec: function(){ recCalls.push(['stop']); return '{"ok":true,"name":"rec_20261216_051200.m4a","size":20480,"durationMs":65000}'; },
  listVoiceRecs: function(){ recCalls.push(['list']); return JSON.stringify(files); },
  playVoiceRec: function(n){ recCalls.push(['play', String(n)]); return '{"ok":true,"name":"' + n + '"}'; },
  stopPlayVoiceRec: function(){ recCalls.push(['stopplay']); return '{"ok":true}'; },
  deleteVoiceRec: function(n){ recCalls.push(['delete', String(n)]); return true; }
};
confirm = function(){ return true; };
t('fmt0', recFmt(0));
t('fmt65', recFmt(65000));
t('fmt_h', recFmt(3661000));
t('size_kb', recSize(20480));
t('size_mb', recSize(3 * 1024 * 1024));
t('start', recStart());
t('label', __els.recBigLabel.textContent);
t('pulse', __els.recPulse.hidden);
t('stop', recStop());
t('label_after', __els.recBigLabel.textContent);
t('stop_toasts', JSON.stringify(__toasts));
t('list_html', __els.recList.innerHTML);
t('list_count', __els.recCount.textContent);
t('play', recPlay('rec_20261216_051200.m4a'));
t('play_html', __els.recList.innerHTML);
t('play_stop', recStopPlay());
t('del', recDelete('rec_20261215_220000.m4a'));
t('rec_calls', JSON.stringify(recCalls));

/* ---- 웹 fallback: 다리가 없으면 안내만 ---- */
AND = null;
__toasts = [];
t('web_start', recStart());
t('web_toast', JSON.stringify(__toasts));
t('web_list', recRefresh());
JSON.stringify(r);
'''])
res = json.loads(quickjs.Context().eval(JS))

check('run_ink', res['ink0'] == '#111111' and res['ink_ok'] is True and res['ink1'] == '#E11D48'
      and res['ink_bad'] is False and res['ink_keep'] == '#E11D48', '검정 → 빨강 · 없는 색은 무시')
check('run_width', res['w_ok'] is True and res['w_bad'] is False and res['w_now'] == 8, '8 만 받는다 · 5 는 무시')
strokes = json.loads(res['draw_strokes'])
check('run_draw', len(strokes) == 2 and all(s['stroke'] == '#E11D48' for s in strokes)
      and all(s['w'] == 8 for s in strokes), '빨간 8px 선으로 그린다 (%r)' % (strokes[:1],))
check('run_smooth', res['draw_curve'] >= 2, '중간점 곡선 (%d)' % res['draw_curve'])
check('run_erase', res['erase_on'] is True and res['erase_state'] is True and res['erase_off'] is False,
      '지우개 켜기/끄기')
e_strokes = json.loads(res['erase_stroke'])
check('run_erase_paint', e_strokes and e_strokes[0]['stroke'] == '#FFFFFF' and e_strokes[0]['w'] == 32,
      '지우개 = 흰색 32px (8 × 4) (%r)' % (e_strokes[:1],))
fills = json.loads(res['clear_fill'])
check('run_clear', res['clear_ret'] is True and fills and fills[0]['fill'] == '#FFFFFF'
      and res['clear_hidden'] is True, '전체 지우기 = 흰색 채우기 + 결과 지움')
check('run_up_small', res['up_small'] is False and res['open_before'] is False, '위로 10px 는 열지 않는다')
check('run_up_open', res['up_ok'] is True and res['up_end'] is True and res['open_after'] is True,
      '손잡이에서 위로 80px → 낙서장이 열린다')
check('run_open_visual', res['open_class'] is True and res['open_hidden'] is False, '.on 클래스 · hidden 해제')
check('run_open_dpr', res['open_size'] == '1080x1500', 'DPR 3 → 1080×1500 (%s)' % res['open_size'])
check('run_dn_canvas', res['dn_canvas'] is False and res['dn_still_open'] is True,
      '캔버스 위에서는 닫히지 않는다')
check('run_dn_small', res['dn_head_small'] is False, '아래로 20px 는 닫지 않는다')
check('run_dn_close', res['dn_head_ok'] is True and res['dn_end'] is True and res['dn_closed'] is False
      and res['dn_hidden'] is True and res['dn_class'] is False,
      '머리에서 아래로 70px → 스르륵 내려가 닫힌다')
check('run_page_end', res['page_off_end'] is False and res['page_at_end'] is True,
      '맨 아래 끝까지 스크롤한 뒤에만 본문에서 밀어도 열린다')
tr_calls = json.loads(res['tr_calls'])
check('run_tr', res['tr_ret'] is True and tr_calls and tr_calls[0][0] == 'askAi'
      and tr_calls[0][2] == 'pad' and tr_calls[0][3] is True,
      'askAi 로 캔버스를 보낸다 (%r)' % (tr_calls[:1],))
check('run_tr_lang', tr_calls and tr_calls[0][4] == 'th', '지금 도착어(태국어)로 물어본다')
check('run_display', res['disp'] == '쓴 글: 오늘 7시\n뜻: วันนี้ 19:00 น.\n메모: 2명',
      'READ → 쓴 글 · MEANING → 뜻 · NOTE → 메모 (%r)' % (res['disp'],))
check('run_speech', res['spk'] == 'วันนี้ 19:00 น. 2명', '번역문·메모를 이어 읽는다 (%r)' % (res['spk'],))
check('run_speech_exact', res['spk'].startswith('วันนี้') and '오늘' not in res['spk'],
      '원문은 읽지 않는다')
check('run_speech_fallback', res['spk_plain'] == '그냥 쓴 글', '형식이 없으면 원문만 읽는다')
check('run_tlang', res['tlang'] == 'th', 'tl 이 auto/빈 값이면 지금 나라 말')
check('run_tr_b64', res['tr_b64'] == 'SMALL', '긴 변 1000px 로 줄여서 보낸다 (%r)' % res['tr_b64'])
check('run_tr_result', '쓴 글: 오늘 7시' in res['tr_result'] and '뜻: วันนี้' in res['tr_result']
      and res['tr_hidden'] is False, '번역이 낙서장에 뜬다')
check('run_save_web', res['save_web'] is True and ['download'] in json.loads(res['save_calls_web']),
      '앱 다리가 없으면 <a download>')
save_app = json.loads(res['save_calls_app'])
check('run_save_app', res['save_app'] is True and save_app[0][0] == 'savePngToGallery'
      and save_app[0][1].startswith('data:image/png')
      and save_app[0][2].startswith('JuneBee-note-') and save_app[0][2].endswith('.png'),
      '앱은 사진첩(MediaStore)으로 (%r)' % (save_app[:1],))
check('run_fmt', res['fmt0'] == '00:00' and res['fmt65'] == '01:05' and res['fmt_h'] == '61:01',
      '00:00 · 01:05 · 61:01')
check('run_size', res['size_kb'] == '20KB' and res['size_mb'] == '3MB',
      '20KB · 3MB (%s / %s)' % (res['size_kb'], res['size_mb']))
check('run_start', res['start'] is True and res['label'] == '⏹️ 녹음 멈춤' and res['pulse'] is False,
      '녹음 시작 → 버튼이 ⏹️ · 펄스 표시')
check('run_stop', res['stop'] is True and res['label_after'] == '🔴 녹음 시작', '멈춤 → 🔴 로 돌아온다')
check('run_stop_toast', any('녹음 저장 완료' in x for x in json.loads(res['stop_toasts'])),
      '저장 안내 (%r)' % (json.loads(res['stop_toasts'])[:2],))
rec_list = res['list_html']
check('run_list', rec_list.count('recrow') == 2 and '01:05' in rec_list and '07' in rec_list
      and '▶️ 듣기' in rec_list and '🗑️ 삭제' in rec_list,
      '목록 2개 · 길이 · 듣기 · 삭제')
check('run_list_count', res['list_count'] == '(2)', '(2)')
check('run_play', res['play'] is True and '⏹️ 정지' in res['play_html'], '듣는 중에는 ⏹️ 정지')
check('run_play_stop', res['play_stop'] is True, '정지')
check('run_del', res['del'] is True, '삭제')
rec_calls = json.loads(res['rec_calls'])
kinds = [c[0] for c in rec_calls]
order = [k for k in kinds if k != 'list']
check('run_bridge_calls', order[:5] == ['start', 'stop', 'play', 'stopplay', 'delete']
      and 'list' in kinds,
      'start → stop → play → stopplay → delete (%r)' % (kinds,))
check('run_web', res['web_start'] is False and any('June bee 앱에서' in x for x in json.loads(res['web_toast'])),
      '웹에서는 안내만 (안전)')
check('run_web_list', res['web_list'] == 0, '웹 목록은 빈 상태')

# ======================================================================
# ⑧ 버전 · 문법 · 같은 파일
# ======================================================================
print('\n[⑧ 버전 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 159')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.5.9')
check('ver_footer', 'June bee Version 1.8.4' in html, '하단 June bee Version 1.8.4')
same = (os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())
check('same_asset', same, 'index.html == assets/index.html')

scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
ok_js, bad = True, ''
for s in scripts:
    if not s.strip():
        continue
    try:
        esprima.parseScript(s)
    except Exception as e:
        ok_js = False
        bad = str(e)[:90]
        break
check('esprima', ok_js, bad or '%d개 script 문법 통과' % len(scripts))

print()
if fails:
    print('실패 %d / %d — %s' % (len(fails), checks[0], ', '.join(fails)))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
