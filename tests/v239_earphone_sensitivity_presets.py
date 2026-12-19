# -*- coding: utf-8 -*-
"""v239 검사 — 🎚️ 이어폰 감도 프리셋(🎧 일반 · 👖 주머니 · 📢 시끄러운 곳 · 🔄 자동) + 🎧 이어폰 마이크로 듣기 (테스트)

 ① 버전 · 공지 · i18n · esprima · assets
    - versionCode 248 / versionName 1.0.51 · 푸터·여행비서·appVersion 7개 국어 · 1.0.51 정확히 9군데
    - v239 공지 카드 7개 국어(비한국어 한글 0) · 각 언어 맨 위(v238 카드보다 앞) · 한국어에 감도 모드·일반·주머니·시끄러운 곳·자동·이어폰 마이크로 듣기
    - v239 i18n 키 23개 × 7개 국어(비한국어 한글 0)
    - v237 테스트 튜닝 제목 그대로 (🎛️ 테스트 튜닝 (출시 전 제거용) · 슬라이더 그대로)
 ② 이어폰 설정 시트 UI — #v239PresetBox(프리셋 4버튼 + 상태 줄) · #v239BtMicChk(기본 꺼짐) · CSS · 순서
 ③ index.html JS — jb239_ear_preset_v1 · jb239_ear_btmic_v1 · 프리셋 4값 · 자동 문턱 · ambientLevel · Native.setEarphoneBtMic
 ④ Kotlin — DeepgramSpeech.onAmbient(워밍업 원본 db 평균) · MainActivity emit("ambientLevel") · gated SCO(이어폰 마이크로 듣기, 기본 OFF)
 ⑤ quickjs 실동작 — 프리셋 적용/저장/전달 · 슬라이더 → custom · 복원 → normal · 값에서 추론 · 망가진 저장값
    · 🔄 자동(ambientLevel -56/-45/-35 · 경계 -50/-40 · 고정 프리셋은 안 바뀜 · 자동 버튼 즉시 적용)
    · 🎧 이어폰 마이크로 듣기 토글(저장 · AND.setEarphoneBtMic · 시트 열 때 동기화)

  python3 tests/v239_earphone_sensitivity_presets.py [index.html 경로]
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
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')
GRADLE = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE, encoding='utf-8').read() if os.path.exists(GRADLE) else ''
JAVA = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
MAIN_KT = open(os.path.join(JAVA, 'MainActivity.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'MainActivity.kt')) else ''
DG_KT = open(os.path.join(JAVA, 'DeepgramSpeech.kt'), encoding='utf-8').read() if os.path.exists(os.path.join(JAVA, 'DeepgramSpeech.kt')) else ''

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uac00-\ud7af]')
fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-92s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-92s %s' % (name, detail))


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
            k += 1
            continue
        if in_blk:
            if c == '*' and n == '/':
                in_blk = False
                k += 2
                continue
            k += 1
            continue
        if in_str:
            if c == '\\':
                k += 2
                continue
            if c == in_str:
                in_str = None
            k += 1
            continue
        if c == '/' and n == '/':
            in_line = True
            k += 2
            continue
        if c == '/' and n == '*':
            in_blk = True
            k += 2
            continue
        if c in '\'"`':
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


def kt_fun(src, name):
    i = src.find('fun ' + name + '(')
    if i < 0:
        return ''
    j = src.find('\n    }', i)
    return src[i:j + 6] if j > 0 else src[i:]


# ======================================================================
print('\n[① 버전 · 공지 · i18n · esprima · assets]')
# ======================================================================
vc = re.search(r'versionCode\s*=\s*(\d+)', GRADLE_TXT)
vn = re.search(r'versionName\s*=\s*"([^"]+)"', GRADLE_TXT)
check('gradle versionCode 251', vc is not None and int(vc.group(1)) == 251, vc.group(1) if vc else '')
check('gradle versionName 1.0.51', vn is not None and vn.group(1) == '1.0.51', vn.group(1) if vn else '')
check('푸터 1.0.51', '<div class="footver">June bee Version 1.0.51</div>' in html)
check('여행비서 버전 표기 1.0.51', re.search(r'id="aiTripVer"[^>]*>June bee Version 1\.0\.51<', html) is not None)
check('appVersion 7개 국어 = 1.0.51 · 1.0.51 정확히 9군데',
      re.search(r"appVersion:\{ko:'June bee Version 1\.0\.51'[^}]*es:'June bee Version 1\.0\.51'\}", html) is not None
      and html.count('1.0.51') == 9, str(html.count('1.0.51')))
cards = re.findall(r'✨ June bee v239 [^<]*</b><span class="ntx">([^<]*)</span>', html)
check('v239 공지 카드 7개 국어 · 비한국어 6장 한글 0건', len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)],
      str(len(cards)))
check('v239 공지가 각 언어 맨 위(v238 카드보다 앞) · 7개 국어',
      html.find('✨ June bee v239 ') < html.find('✨ June bee v238 ')
      and html.count('✨ June bee v239 ') == 7
      and all(("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v251 " % lg) in html for lg in LANGS))
check('v239 공지 한국어 — 감도 모드 · 일반 · 주머니 · 시끄러운 곳 · 자동 · 이어폰 마이크로 듣기',
      len(cards) == 7 and all(k in cards[0] for k in ['감도 모드', '일반 모드', '주머니 모드', '시끄러운 곳', '자동', '이어폰 마이크로 듣기', 'SCO']),
      (cards[0][:90] if cards else ''))

I18N = cut('  var V215_I18N = {', '\n  };', html)
new_keys = ['v239PresetTitle', 'v239PresetHint', 'v239PresetNormal', 'v239PresetNormalSub', 'v239PresetPocket', 'v239PresetPocketSub',
            'v239PresetNoisy', 'v239PresetNoisySub', 'v239PresetAuto', 'v239PresetAutoSub',
            'v239PresetNameNormal', 'v239PresetNamePocket', 'v239PresetNameNoisy', 'v239PresetNameAuto', 'v239PresetCustom',
            'v239PresetNow', 'v239PresetAutoState', 'v239PresetToast', 'v239AutoToast',
            'v239BtMic', 'v239BtMicHint', 'v239BtMicOnToast', 'v239BtMicOffToast']
bad_i18n = []
i18n_vals = {}
for k in new_keys:
    m = re.search(r'\n    %s:\{([^\n]*)\},?[ \t]*\n' % re.escape(k), I18N)
    if not m:
        bad_i18n.append(k + ':missing')
        continue
    body = m.group(1)
    d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, body)
        if not mm or not mm.group(1).strip():
            bad_i18n.append(k + ':' + lg)
        elif lg != 'ko' and HANGUL.search(mm.group(1)):
            bad_i18n.append(k + ':' + lg + ':hangul')
        else:
            d[lg] = mm.group(1).replace("\\'", "'")
    i18n_vals[k] = d
check('v239 i18n %d개 키 × 7개 국어 (비한국어 한글 0)' % len(new_keys), not bad_i18n, str(bad_i18n[:4]))
check('v239 문구 — 🎚️ 감도 모드 · 🎧 일반 모드 · 👖 주머니 모드 · 📢 시끄러운 곳 · 🔄 자동 · 직접 조절',
      i18n_vals.get('v239PresetTitle', {}).get('ko') == '🎚️ 감도 모드'
      and i18n_vals.get('v239PresetNormal', {}).get('ko') == '🎧 일반 모드'
      and i18n_vals.get('v239PresetPocket', {}).get('ko') == '👖 주머니 모드'
      and i18n_vals.get('v239PresetNoisy', {}).get('ko') == '📢 시끄러운 곳'
      and i18n_vals.get('v239PresetAuto', {}).get('ko') == '🔄 자동'
      and i18n_vals.get('v239PresetCustom', {}).get('ko') == '직접 조절'
      and i18n_vals.get('v239PresetNow', {}).get('ko') == '지금: {name}')
check('v239 자동 문구 — 🔄 자동 · 지금 {name} ({db}) · 주변 소리에 맞춰 스스로',
      i18n_vals.get('v239PresetAutoState', {}).get('ko') == '🔄 자동 · 지금 {name} ({db})'
      and i18n_vals.get('v239PresetAutoSub', {}).get('ko') == '주변 소리에 맞춰 스스로')
check('v239 이어폰 마이크로 듣기 문구 — 🎧 이어폰 마이크로 듣기 (테스트) · SCO · 이어폰 모드에서만',
      i18n_vals.get('v239BtMic', {}).get('ko') == '🎧 이어폰 마이크로 듣기 (테스트)'
      and 'SCO' in i18n_vals.get('v239BtMicHint', {}).get('ko', '')
      and '이어폰 모드에서만' in i18n_vals.get('v239BtMicHint', {}).get('ko', ''))

blocks_js = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
ok_js, err = True, ''
for bi, b in enumerate(blocks_js):
    try:
        esprima.parseScript(b)
    except Exception as e:
        ok_js, err = False, 'block %d: %s' % (bi, str(e)[:140])
        break
check('esprima — 모든 <script>', ok_js, err or ('%d블록' % len(blocks_js)))
check('assets/index.html 과 바이트 동일', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read())

# ======================================================================
print('\n[② 이어폰 설정 시트 UI — #v239PresetBox · #v239BtMicChk · 슬라이더(v237) 그대로]')
# ======================================================================
sheet = cut('<div id="v221EarSheet" hidden>', '<!-- ==== v163', html)
check('#v221EarCard 안 — #v230EarCueHint 아래 · #v239PresetBox → #v239BtMicChk → #v237TuneBox → #v221EarCloseBtn 순서',
      all(x in sheet for x in ['id="v221EarCard"', 'id="v230EarCueHint"', 'id="v239PresetBox"', 'id="v239BtMicChk"', 'id="v237TuneBox"', 'id="v221EarCloseBtn"'])
      and sheet.find('id="v230EarCueHint"') < sheet.find('id="v239PresetBox"') < sheet.find('id="v239BtMicChk"')
      < sheet.find('id="v237TuneBox"') < sheet.find('id="v221EarCloseBtn"'))
check('#v239PresetBox — 제목 🎚️ 감도 모드 · 안내 · 상태 줄 #v239PresetState · 4버튼(일반·주머니·시끄러운 곳·자동)',
      '🎚️ 감도 모드' in sheet and 'id="v239PresetHint"' in sheet and 'id="v239PresetState"' in sheet
      and '상황을 고르면 증폭·소음 문턱·말 끝 대기 시간이 한 번에 맞춰져요' in sheet
      and all(x in sheet for x in ['id="v239BtnNormal"', 'id="v239BtnPocket"', 'id="v239BtnNoisy"', 'id="v239BtnAuto"'])
      and 'data-v239-preset="normal"' in sheet and 'data-v239-preset="pocket"' in sheet
      and 'data-v239-preset="noisy"' in sheet and 'data-v239-preset="auto"' in sheet
      and 'button' in sheet and 'type="button"' in sheet)
check('프리셋 버튼 라벨 — 🎧 일반 모드 · 👖 주머니 모드 · 📢 시끄러운 곳 · 🔄 자동 + 짧은 설명 + aria-pressed',
      all(x in sheet for x in ['🎧 일반 모드', '👖 주머니 모드', '📢 시끄러운 곳', '🔄 자동', '조용한 실내·카페', '폰을 주머니에 넣고 걸을 때', '거리·식당·시장', '주변 소리에 맞춰 스스로'])
      and 'id="v239BtnNormal" data-v239-preset="normal" aria-pressed="true"' in sheet
      and 'id="v239BtnPocket" data-v239-preset="pocket" aria-pressed="false"' in sheet
      and 'id="v239BtnNoisy" data-v239-preset="noisy" aria-pressed="false"' in sheet
      and 'id="v239BtnAuto" data-v239-preset="auto" aria-pressed="false"' in sheet
      and 'class="v239preset on" id="v239BtnNormal"' in sheet)
check('#v239BtMicChk — 체크박스 기본 꺼짐(checked 없음 · <input type="checkbox" id="v239BtMicChk">) · 라벨 · 안내(SCO)',
      '<input type="checkbox" id="v239BtMicChk">' in sheet
      and '🎧 이어폰 마이크로 듣기 (테스트)' in sheet
      and 'id="v239BtMicHint"' in sheet and 'SCO' in sheet and '이어폰 모드에서만' in sheet
      and re.search(r'<input[^>]*id="v239BtMicChk"[^>]*checked', sheet) is None)
# v237 슬라이더 블록은 손대지 않는다 (사용자 지시: "슬라이더는 그대로 둬")
check('v237 블록 그대로 — 제목 🎛️ 테스트 튜닝 (출시 전 제거용) · 슬라이더 3개·게이트·기본값 복원 변경 없음',
      '🎛️ 테스트 튜닝 (출시 전 제거용)' in sheet
      and all(x in sheet for x in ['id="v237Gain"', 'id="v237FloorDb"', 'id="v237GateChk"', 'id="v237Endpoint"', 'id="v237TuneReset"'])
      and '세부 조절' not in sheet
      and i18n_vals.get('v237TuneTitle', {}).get('ko', '') in ('', '🎛️ 테스트 튜닝 (출시 전 제거용)')
      and "v237TuneTitle:{ko:'🎛️ 테스트 튜닝 (출시 전 제거용)'" in html)
css239 = cut('/* v239 🎚️ 이어폰 감도 프리셋', '/* ==== /v222 ==== */', html)
check('CSS — #v239PresetBox · .v239presets · .v239preset(최소 높이 46px ≥ 40 · width 100% · box-sizing) · .on 강조 · #v239PresetState',
      all(x in css239 for x in ['#v239PresetBox{', '.v239presets{', '.v239preset{', '.v239preset.on{', '.v239presetname{', '.v239presetsub{', '#v239PresetState{'])
      and 'min-height:46px' in css239 and 'width:100%' in css239 and 'box-sizing:border-box' in css239
      and '.v239preset.on{border-color:var(--accent);background:var(--accent);color:#fff' in css239)

# ======================================================================
print('\n[③ index.html JS — 프리셋 · 자동 · 이어폰 마이크로 듣기]')
# ======================================================================
check("localStorage 키 — V239_LS_EAR_PRESET 'jb239_ear_preset_v1' · V239_LS_EAR_BTMIC 'jb239_ear_btmic_v1'",
      "var V239_LS_EAR_PRESET = 'jb239_ear_preset_v1';" in html
      and "var V239_LS_EAR_BTMIC = 'jb239_ear_btmic_v1';" in html)
check('프리셋 값 — normal(1.8/-42/1300) · pocket(3.2/-56/1100) · noisy(1.4/-34/1100) · gateOn 모두 true',
      'normal: { gain: 1.8, gateOn: true, floorDb: -42, endpointMs: 1300 }' in html
      and 'pocket: { gain: 3.2, gateOn: true, floorDb: -56, endpointMs: 1100 }' in html
      and 'noisy:  { gain: 1.4, gateOn: true, floorDb: -34, endpointMs: 1100 }' in html)
check('자동 문턱 상수 — V239_AUTO_NOISY_DB = -40 · V239_AUTO_POCKET_DB = -50 (≥ -40 시끄러운 곳 · ≥ -50 주머니 · 그 아래 일반)',
      'var V239_AUTO_NOISY_DB = -40;' in html and 'var V239_AUTO_POCKET_DB = -50;' in html
      and 'if(n >= V239_AUTO_NOISY_DB) return \'noisy\';' in func_src(html, 'v239AutoPick')
      and 'if(n >= V239_AUTO_POCKET_DB) return \'pocket\';' in func_src(html, 'v239AutoPick'))
check('v239 함수 모음 — 프리셋 적용/그리기/추론 · 자동 고르기/ambientLevel · 이어폰 마이크로 듣기',
      all(('function ' + f + '(') in html for f in [
          'v239Preset', 'v239PresetMatch', 'v239ApplyPreset', 'v239ApplyPresetValues', 'v239PaintPresets', 'v239MarkCustom', 'v239SetPresetKey',
          'v239AutoPick', 'v239OnAmbient', 'v239PaintPresetBtn', 'v239AmbientLabel',
          'v239BtMicOn', 'v239SyncNativeBtMic', 'v239PaintBtMic', 'v239SetBtMic', 'v239OnBtMicChange']))
ap = func_src(html, 'v239ApplyPreset')
check('v239ApplyPreset — 프리셋 id 저장(jb239_ear_preset_v1) → v239ApplyPresetValues → v237SaveEarTune(4값) · auto 는 자동 고른 값 + id auto 유지',
      'v221LsSet(V239_LS_EAR_PRESET, key)' in ap and 'v239ApplyPresetValues(key)' in ap
      and "key === 'auto'" in ap and "v221LsSet(V239_LS_EAR_PRESET, 'auto')" in ap and 'v239AutoPick(v239AmbientDb)' in ap)
apv = func_src(html, 'v239ApplyPresetValues')
check('v239ApplyPresetValues — v237SaveEarTune({ gain, gateOn, floorDb, endpointMs }) (기존 저장·네이티브 전달 경로)',
      'v237SaveEarTune(vals)' in apv and 'gain: p.gain, gateOn: p.gateOn, floorDb: p.floorDb, endpointMs: p.endpointMs' in apv)
oa = func_src(html, 'v239OnAmbient')
check('v239OnAmbient — 마지막 ambient db 기억 · auto 일 때만 고른 값 적용(프리셋 id 는 auto 유지) · 고정 프리셋은 건드리지 않는다',
      'v239AmbientDb = n' in oa and "if(id !== 'auto') return id;" in oa and 'v239ApplyPresetValues(pick)' in oa)
check('슬라이더·게이트 핸들러 4개 → v239MarkCustom() (직접 움직이면 custom · auto 탈출)',
      all('v239MarkCustom()' in func_src(html, f) for f in ['v237OnGainInput', 'v237OnFloorInput', 'v237OnGateChange', 'v237OnEndpointInput']))
check("v237ResetEarTune → v239SetPresetKey('normal') · v237TuneClean 은 4키 모양 그대로",
      "v239SetPresetKey('normal')" in func_src(html, 'v237ResetEarTune')
      and 'return { gain: g, gateOn: on, floorDb: f, endpointMs: e };' in func_src(html, 'v237TuneClean'))
check('v221EarSheetOpen — v239PaintPresets() · v239PaintBtMic()+v239SyncNativeBtMic() 도 같이 · v237PaintTune/Sync 그대로',
      'v239PaintPresets()' in func_src(html, 'v221EarSheetOpen') and 'v239PaintBtMic()' in func_src(html, 'v221EarSheetOpen')
      and 'v239SyncNativeBtMic()' in func_src(html, 'v221EarSheetOpen') and 'v237SyncNativeTune()' in func_src(html, 'v221EarSheetOpen'))
check('v221PaintEar → v239PaintPresets() · v239PaintBtMic() · v221Wire 시작 시 v239PaintPresets()+v239PaintBtMic()+v239SyncNativeBtMic()',
      'v239PaintPresets()' in func_src(html, 'v221PaintEar') and 'v239PaintBtMic()' in func_src(html, 'v221PaintEar')
      and 'try{ v239PaintPresets(); }catch(eP239w){}' in html and 'v239PaintBtMic(); v239SyncNativeBtMic(); }catch(eB239w)' in html)
check("v221Wire — 프리셋 버튼 4개 click · #v239BtMicChk change 연결",
      all(s in html for s in ["on('v239BtnNormal', 'click', function(){ v239ApplyPreset('normal'); })",
                              "on('v239BtnPocket', 'click', function(){ v239ApplyPreset('pocket'); })",
                              "on('v239BtnNoisy', 'click', function(){ v239ApplyPreset('noisy'); })",
                              "on('v239BtnAuto', 'click', function(){ v239ApplyPreset('auto'); })",
                              "on('v239BtMicChk', 'change', v239OnBtMicChange)"]))
check('Native.setEarphoneBtMic 래퍼 — B.setEarphoneBtMic(!!on) · 없으면 false',
      'Native.setEarphoneBtMic = function(on){' in html
      and 'if(B && typeof B.setEarphoneBtMic === \'function\') return !!B.setEarphoneBtMic(!!on);' in html)
check('v239SyncNativeBtMic — AND.setEarphoneBtMic(on) 호출 · v239SetBtMic — jb239_ear_btmic_v1 로 저장(1/0) + 네이티브 + 다시 그리기 + 토스트',
      'AND.setEarphoneBtMic(on)' in func_src(html, 'v239SyncNativeBtMic')
      and "v221LsSet(V239_LS_EAR_BTMIC, on ? '1' : '0')" in func_src(html, 'v239SetBtMic')
      and 'v239SyncNativeBtMic(on)' in func_src(html, 'v239SetBtMic') and 'v239PaintBtMic()' in func_src(html, 'v239SetBtMic'))
check('ambientLevel 수신 — __jbOn(dispatcher) 로 on(\'ambientLevel\') + CustomEvent(android:ambientLevel) 폴백 · __jbOn = on 노출',
      "window.__jbOn('ambientLevel', onAmb)" in html and 'android:ambientLevel' in html
      and 'window.__jbOn = on;' in html and 'v239OnAmbient(d && d.db)' in html)
check('window.jb239 내보내기 — preset/apply/paint/markCustom/autoPick/onAmbient/btMicOn/setBtMic · jb237 에 v239 헬퍼',
      'window.jb239 = {' in html and 'preset:v239Preset, match:v239PresetMatch, apply:v239ApplyPreset, paint:v239PaintPresets' in html
      and 'autoPick:v239AutoPick, onAmbient:v239OnAmbient' in html
      and 'btMicOn:v239BtMicOn, setBtMic:v239SetBtMic' in html
      and 'v239Preset:v239Preset, v239ApplyPreset:v239ApplyPreset, v239PaintPresets:v239PaintPresets' in html)

# ======================================================================
print('\n[④ Kotlin — onAmbient(워밍업 평균) · emit ambientLevel · gated SCO 이어폰 마이크로 듣기]')
# ======================================================================
cb = cut('interface Callback {', '\n    }', DG_KT)
check('DeepgramSpeech.Callback — fun onAmbient(db: Double) {} 기본 구현 (기존 구현체도 컴파일된다)',
      'fun onAmbient(db: Double) {}' in cb)
check('DeepgramSpeech — 워밍업 원본 db 누적(warmupSum += db · warmupN++) → warmedUp=true 직후 평균 ambientDb → try { callback.onAmbient(ambientDb) } → 그다음 -50 자름',
      'var warmupSum = 0.0' in DG_KT and 'var warmupN = 0' in DG_KT
      and 'warmupSum += db' in DG_KT and 'warmupN++' in DG_KT
      and 'val ambientDb = if (warmupN > 0) warmupSum / warmupN else db' in DG_KT
      and 'try { callback.onAmbient(ambientDb) } catch (t: Throwable) { }' in DG_KT
      and DG_KT.find('warmedUp = true') < DG_KT.find('val ambientDb = if (warmupN > 0)')
      < DG_KT.find('callback.onAmbient(ambientDb)') < DG_KT.find('if (noiseDb > NOISE_FLOOR_MAX_DB) noiseDb = NOISE_FLOOR_MAX_DB', DG_KT.find('warmedUp = true')))
sd = cut('private fun startDeepgram(gen: Int, langTag: String)', 'private fun listenWithRecognizer(', MAIN_KT)
check('MainActivity — startDeepgram 의 Callback 에 override fun onAmbient(db: Double) — 세대 확인 뒤 emit("ambientLevel", "db" to db)',
      'override fun onAmbient(db: Double) {' in sd
      and 'if (gen != srGeneration) return' in sd.split('override fun onAmbient(db: Double) {')[1][:200]
      and 'emit("ambientLevel", "db" to db)' in sd)
check('MainActivity — 🎧 이어폰 마이크로 듣기(테스트): 필드 earphoneBtMicTest 기본 false · JsBridge setEarphoneBtMic(on: Boolean): Boolean → deepgramSpeech.setEarphoneBtMicTest · 끄면 releaseBluetoothMic(force=true)',
      '@Volatile private var earphoneBtMicTest = false' in MAIN_KT
      and 'fun setEarphoneBtMic(on: Boolean): Boolean {' in MAIN_KT
      and 'earphoneBtMicTest = on' in MAIN_KT and 'deepgramSpeech?.setEarphoneBtMicTest(on)' in MAIN_KT
      and 'if (!on) {\n                    /* v250 🎧 껐을 때' in MAIN_KT and 'ui.post { try { releaseBluetoothMic(force = true) } catch (t: Throwable) { } }' in MAIN_KT
      and 'ds.setEarphoneBtMicTest(earphoneBtMicTest)' in MAIN_KT)
acq = kt_fun(MAIN_KT, 'acquireBluetoothMic')
gate = acq.find('if (earphoneMode && earphoneBtMicTest) {')
check('MainActivity.acquireBluetoothMic — earphoneMode && earphoneBtMicTest 일 때만 옛 SCO 경로(setCommunicationDevice · startBluetoothSco · MODE_IN_COMMUNICATION · btColdStart = ok · setEarphoneBtMic(ok))',
      gate >= 0 and gate < acq.find('am.setCommunicationDevice(dev)') and gate < acq.find('am.startBluetoothSco()')
      and 'btColdStart = ok' in acq and 'deepgramSpeech?.setEarphoneBtMic(ok)' in acq
      and 'am.mode = AudioManager.MODE_IN_COMMUNICATION' in acq)
check('MainActivity.acquireBluetoothMic — 그 밖(기본 OFF · 수동 · 🔒 · 자동 대화)은 v235 그대로 releaseBluetoothMic(force = true) 후 false',
      acq.rfind('releaseBluetoothMic(force = true)') > gate and acq.rfind('return false') > gate
      and 'if (earphoneMode && earphoneBtMicTest) {' in acq)
check('DeepgramSpeech — earBtMicTestOn 기본 false · setEarphoneBtMicTest(on) (setEarphoneBtMic 과 별개) · useBluetoothInput 은 s.earphone && earBtMicTestOn 일 때만 SCO',
      '@Volatile private var earBtMicTestOn = false' in DG_KT and 'fun setEarphoneBtMicTest(on: Boolean) {' in DG_KT
      and 'fun setEarphoneBtMic(on: Boolean) {' in DG_KT
      and 'if (!(s.earphone && earBtMicTestOn)) return false' in DG_KT and 'val cur = am.communicationDevice' in DG_KT
      and DG_KT.split('private fun useBluetoothInput(s: Session): Boolean {')[1][:400].count('return false') >= 1)

# ======================================================================
print('\n[⑤ quickjs 실동작 — 프리셋 · 자동 · 이어폰 마이크로 듣기]')
# ======================================================================
_s = html.find('/* ==== v215 🪭 부드러운 부채꼴 퀵 메뉴 · 🌤️ 날씨/🆘 SOS 퀵 메뉴 · 비상 연락처 · 라이브 HUD')
_e = html.find('/* ==== /v215 ==== */', _s)
V215_JS = html[_s:_e]
check('v215~v239 JS 블록 추출', len(V215_JS) > 100000 and 'function v239ApplyPreset' in V215_JS, str(len(V215_JS)))

v219_test_path = os.path.join(HERE, 'v219_travel_weather_gear.py')
v219_src = open(v219_test_path, encoding='utf-8').read()
mi = v219_src.find("MOCK = r'''")
mj = v219_src.find("'''", mi + len("MOCK = r'''"))
MOCK = v219_src[mi + len("MOCK = r'''"):mj]

v221_test_path = os.path.join(HERE, 'v221_earphone_and_voice_sos.py')
v221_src = open(v221_test_path, encoding='utf-8').read()
hi = v221_src.find("HARNESS = r'''")
hj = v221_src.find("'''", hi + len("HARNESS = r'''"))
HARNESS = v221_src[hi + len("HARNESS = r'''"):hj]

EXTRA = r'''
/* v237 추가 — 🎛️ 테스트 튜닝 요소 · AND.setEarphoneTune 모의 */
['v237TuneBox','v237TuneHead','v237TuneHint','v237Gain','v237GainLab','v237GainVal','v237FloorDb','v237FloorLab','v237FloorVal','v237GateChk','v237GateLab','v237Endpoint','v237EndpointLab','v237EndpointVal','v237TuneReset'].forEach(__el2);
__els['v237GateChk'].checked = true;
var __tuneCalls = [];
window.__tuneCalls = __tuneCalls;
AND.setEarphoneTune = function(gain, gateOn, floorDb, endpointMs){ __tuneCalls.push([gain, gateOn, floorDb, endpointMs]); return true; };
/* v239 추가 — 🎚️ 감도 프리셋 요소 · 🎧 이어폰 마이크로 듣기 체크박스 · 네이티브 모의 · ambientLevel 가로채기 */
['v239PresetBox','v239PresetHead','v239PresetHint','v239PresetState',
 'v239BtnNormal','v239BtnNormalLab','v239BtnNormalSub','v239BtnPocket','v239BtnPocketLab','v239BtnPocketSub',
 'v239BtnNoisy','v239BtnNoisyLab','v239BtnNoisySub','v239BtnAuto','v239BtnAutoLab','v239BtnAutoSub',
 'v239BtMicChk','v239BtMicLab','v239BtMicHint'].forEach(__el2);
var __btCalls = [];
window.__btCalls = __btCalls;
AND.setEarphoneBtMic = function(on){ __btCalls.push(!!on); return true; };
var __jbOns = {};
window.__jbOns = __jbOns;
window.__jbOn = function(ev, fn){ __jbOns[ev] = fn; return true; };
'''

ctx = quickjs.Context()
ctx.eval(MOCK)
ctx.eval(HARNESS)
ctx.eval(EXTRA)
ctx.eval(V215_JS)


def flush(c, n=600):
    for _ in range(n):
        try:
            if not c.execute_pending_job():
                break
        except Exception as e:
            print('   job err', str(e)[:200])
            break


flush(ctx)


def J(code):
    return json.loads(ctx.eval(code))


q0 = J(r'''
__out = {};
var J37 = window.jb237, J39 = window.jb239;
__out.has39 = (typeof J39 === 'object' && J39 !== null);
__out.key = J39.presetKey();
__out.ids = J39.ids();
__out.presets = J39.presets();
__out.th = J39.thresholds();
__out.preset0 = J39.preset();
__out.ls0 = __store['jb239_ear_preset_v1'];
__out.jb237ls0 = (__store['jb237_ear_tune_v1'] === undefined) ? null : JSON.parse(__store['jb237_ear_tune_v1']);
__out.tune0 = J37.tune();
__out.head = __els['v239PresetHead'].textContent;
__out.hint = __els['v239PresetHint'].textContent;
__out.state0 = __els['v239PresetState'].textContent;
__out.labs = [__els['v239BtnNormalLab'].textContent, __els['v239BtnPocketLab'].textContent, __els['v239BtnNoisyLab'].textContent, __els['v239BtnAutoLab'].textContent];
__out.subs = [__els['v239BtnNormalSub'].textContent, __els['v239BtnPocketSub'].textContent, __els['v239BtnNoisySub'].textContent, __els['v239BtnAutoSub'].textContent];
__out.on = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
__out.aria = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].getAttribute('aria-pressed'); });
__out.btKey = J39.btMicKey();
__out.btOn0 = J39.btMicOn();
__out.btChk0 = __els['v239BtMicChk'].checked;
__out.btCalls0 = __btCalls.slice();
__out.btLab = __els['v239BtMicLab'].textContent;
__out.btHint = __els['v239BtMicHint'].textContent;
__out.amb0 = J39.ambientDb();
__out.tuneCalls0 = __tuneCalls.slice();
__out.hasOn = (typeof __jbOns['ambientLevel'] === 'function');
__out.jb237helpers = [typeof J37.v239Preset, typeof J37.v239ApplyPreset, typeof J37.v239PaintPresets, typeof J37.v239AutoPick, typeof J37.v239OnAmbient];
JSON.stringify(__out);
''')
check('quickjs: 시작 상태 — 키 jb239_ear_preset_v1 · 프리셋 normal(기본값과 일치) · jb237 저장값은 4키 {1.8,true,-42,1300} · jb239 도 normal 로 기록',
      q0.get('has39') is True and q0.get('key') == 'jb239_ear_preset_v1'
      and q0.get('preset0') == 'normal' and q0.get('ls0') == 'normal'
      and q0.get('jb237ls0') in (None, {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300})
      and q0.get('tune0') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}, str(q0)[:300])
check('quickjs: 프리셋 표 · 문턱 — normal/pocket/noisy/id 목록 · noisyDb -40 · pocketDb -50',
      q0.get('ids') == ['normal', 'pocket', 'noisy']
      and q0.get('presets') == {'normal': {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300},
                                'pocket': {'gain': 3.2, 'gateOn': True, 'floorDb': -56, 'endpointMs': 1100},
                                'noisy': {'gain': 1.4, 'gateOn': True, 'floorDb': -34, 'endpointMs': 1100}}
      and q0.get('th') == {'noisyDb': -40, 'pocketDb': -50}, str(q0.get('th')))
check('quickjs: 화면 문구 — 🎚️ 감도 모드 · 4버튼 라벨/설명 · 지금: 일반 모드 · 일반 버튼만 on/aria-pressed=true',
      q0.get('head') == '🎚️ 감도 모드'
      and q0.get('labs') == ['🎧 일반 모드', '👖 주머니 모드', '📢 시끄러운 곳', '🔄 자동']
      and q0.get('subs') == ['조용한 실내·카페', '폰을 주머니에 넣고 걸을 때', '거리·식당·시장', '주변 소리에 맞춰 스스로']
      and q0.get('state0') == '지금: 일반 모드'
      and q0.get('on') == [True, False, False, False] and q0.get('aria') == ['true', 'false', 'false', 'false'], str([q0.get('state0'), q0.get('on')]))
check('quickjs: 🎧 이어폰 마이크로 듣기 — 기본 꺼짐(체크박스 false · btMicOn false) · 키 jb239_ear_btmic_v1 · 네이티브에 false 전달 · 라벨/안내',
      q0.get('btKey') == 'jb239_ear_btmic_v1' and q0.get('btOn0') is False and q0.get('btChk0') is False
      and (q0.get('btCalls0') or [None])[-1] is False and q0.get('btCalls0').count(True) == 0
      and q0.get('btLab') == '🎧 이어폰 마이크로 듣기 (테스트)' and 'SCO' in q0.get('btHint', ''))
check('quickjs: ambientLevel 이벤트 등록됨 · 마지막 ambient db 는 아직 없음(null) · jb237 에도 v239 헬퍼 내보내짐',
      q0.get('hasOn') is True and q0.get('amb0') is None
      and q0.get('jb237helpers') == ['function', 'function', 'function', 'function', 'function'])

q1 = J(r'''
__out = {};
var J37 = window.jb237, J39 = window.jb239;
function act(){ __tuneCalls.length = 0; }
/* 👖 주머니 모드 탭 */
act(); __els['v239BtnPocket']._l['click'][0]();
__out.p1 = J37.tune(); __out.p1call = __tuneCalls[__tuneCalls.length - 1]; __out.p1ls = JSON.parse(__store['jb237_ear_tune_v1']);
__out.p1id = J39.preset(); __out.p1ps = __store['jb239_ear_preset_v1']; __out.p1state = __els['v239PresetState'].textContent;
__out.p1toast = __toasts[__toasts.length - 1];
__out.p1on = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
__out.p1sl = [String(__els['v237Gain'].value), String(__els['v237FloorDb'].value), String(__els['v237Endpoint'].value), __els['v237GateChk'].checked];
__out.p1val = [__els['v237GainVal'].textContent, __els['v237FloorVal'].textContent, __els['v237EndpointVal'].textContent];
/* 📢 시끄러운 곳 탭 */
act(); __els['v239BtnNoisy']._l['click'][0]();
__out.n1 = J37.tune(); __out.n1call = __tuneCalls[__tuneCalls.length - 1]; __out.n1id = J39.preset(); __out.n1state = __els['v239PresetState'].textContent;
/* 🎧 일반 모드 탭 */
act(); __els['v239BtnNormal']._l['click'][0]();
__out.r1 = J37.tune(); __out.r1call = __tuneCalls[__tuneCalls.length - 1]; __out.r1id = J39.preset(); __out.r1state = __els['v239PresetState'].textContent;
/* 🔄 자동 탭 — 아직 ambient db 없음 → 일반 값으로 시작, id 는 auto 유지 */
act(); __els['v239BtnAuto']._l['click'][0]();
__out.a1 = J37.tune(); __out.a1call = __tuneCalls[__tuneCalls.length - 1]; __out.a1id = J39.preset(); __out.a1ps = __store['jb239_ear_preset_v1'];
__out.a1state = __els['v239PresetState'].textContent; __out.a1toast = __toasts[__toasts.length - 1];
__out.a1on = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
/* 🔄 자동 버튼 / 무효 id 안전 */
__out.bad = J39.apply('whatever');
__out.autoPick = [J39.autoPick(-50), J39.autoPick(-50.1), J39.autoPick(-40), J39.autoPick(-40.1), J39.autoPick(-55), J39.autoPick(-30), J39.autoPick(null), J39.autoPick(undefined), J39.autoPick('x')];
JSON.stringify(__out);
''')
check('quickjs: 👖 주머니 모드 탭 → {3.2, true, -56, 1100} 저장·슬라이더·라벨 · AND.setEarphoneTune(3.2, true, -56, 1100) 호출 · id pocket',
      q1.get('p1') == {'gain': 3.2, 'gateOn': True, 'floorDb': -56, 'endpointMs': 1100}
      and q1.get('p1call') == [3.2, True, -56, 1100]
      and q1.get('p1ls') == {'gain': 3.2, 'gateOn': True, 'floorDb': -56, 'endpointMs': 1100}
      and q1.get('p1id') == 'pocket' and q1.get('p1ps') == 'pocket'
      and q1.get('p1sl') == ['3.2', '-56', '1100', True] and q1.get('p1val') == ['3.2x', '-56dB', '1100ms'], str(q1)[:260])
check('quickjs: 주머니 모드 — 주머니 버튼만 활성 · 상태 "지금: 주머니 모드" · 토스트에 주머니 모드',
      q1.get('p1on') == [False, True, False, False] and q1.get('p1state') == '지금: 주머니 모드'
      and '주머니 모드' in (q1.get('p1toast') or ''), q1.get('p1toast'))
check('quickjs: 📢 시끄러운 곳 탭 → {1.4, true, -34, 1100} · AND.setEarphoneTune(1.4, true, -34, 1100) · 상태에 시끄러운 곳',
      q1.get('n1') == {'gain': 1.4, 'gateOn': True, 'floorDb': -34, 'endpointMs': 1100}
      and q1.get('n1call') == [1.4, True, -34, 1100] and q1.get('n1id') == 'noisy'
      and '시끄러운 곳' in (q1.get('n1state') or ''), str([q1.get('n1call'), q1.get('n1state')]))
check('quickjs: 🎧 일반 모드 탭 → {1.8, true, -42, 1300} · AND.setEarphoneTune(1.8, true, -42, 1300) · "지금: 일반 모드"',
      q1.get('r1') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q1.get('r1call') == [1.8, True, -42, 1300] and q1.get('r1id') == 'normal' and q1.get('r1state') == '지금: 일반 모드')
check('quickjs: 🔄 자동 탭(ambient 없음) → 일반 값 {1.8,true,-42,1300} 즉시 적용 · id auto 유지 · 상태 "🔄 자동 · 지금 일반 모드 (—)" · 자동 버튼만 on',
      q1.get('a1') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q1.get('a1call') == [1.8, True, -42, 1300] and q1.get('a1id') == 'auto' and q1.get('a1ps') == 'auto'
      and q1.get('a1state') == '🔄 자동 · 지금 일반 모드 (—)' and q1.get('a1on') == [False, False, False, True]
      and '자동' in (q1.get('a1toast') or ''), str([q1.get('a1state'), q1.get('a1toast')]))
check('quickjs: v239AutoPick 경계 — -50 주머니 · -50.1 일반 · -40 시끄러운 곳 · -40.1 주머니 · -55 일반 · -30 시끄러운 곳 · null/undefined/문자 → 일반',
      q1.get('autoPick') == ['pocket', 'normal', 'noisy', 'pocket', 'normal', 'noisy', 'normal', 'normal', 'normal'], str(q1.get('autoPick')))

q2 = J(r'''
__out = {};
var J37 = window.jb237, J39 = window.jb239;
function amb(db){ __tuneCalls.length = 0; __jbOns['ambientLevel']({ event:'ambientLevel', db:db }); return __tuneCalls.slice(); }
/* preset = auto 상태 */
__out.id0 = J39.preset();
__out.c56 = amb(-56);
__out.t56 = J37.tune(); __out.id56 = J39.preset(); __out.ps56 = __store['jb239_ear_preset_v1'];
__out.s56 = __els['v239PresetState'].textContent;
__out.on56 = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
__out.c45 = amb(-45);
__out.t45 = J37.tune(); __out.id45 = J39.preset(); __out.s45 = __els['v239PresetState'].textContent;
__out.c35 = amb(-35);
__out.t35 = J37.tune(); __out.id35 = J39.preset(); __out.s35 = __els['v239PresetState'].textContent;
__out.a50 = amb(-50); __out.t50 = J37.tune();
__out.a40 = amb(-40); __out.t40 = J37.tune();
/* 직접 호출도 같은 결과 */
__out.d = J39.onAmbient(-56); __out.idD = J39.preset(); __out.tD = J37.tune();
JSON.stringify(__out);
''')
check('quickjs: 🔄 자동 + ambientLevel(-56) → 일반 값 {1.8,true,-42,1300} · AND.setEarphoneTune(1.8,true,-42,1300) · 프리셋은 auto 그대로',
      q2.get('id0') == 'auto' and q2.get('c56') == [[1.8, True, -42, 1300]]
      and q2.get('t56') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q2.get('id56') == 'auto' and q2.get('ps56') == 'auto'
      and q2.get('s56') == '🔄 자동 · 지금 일반 모드 (-56dB)' and q2.get('on56') == [False, False, False, True], str(q2.get('s56')))
check('quickjs: 🔄 자동 + ambientLevel(-45) → 주머니 {3.2,true,-56,1100} · AND.setEarphoneTune(3.2,true,-56,1100) · auto 유지 · 상태 "🔄 자동 · 지금 주머니 모드 (-45dB)"',
      q2.get('c45') == [[3.2, True, -56, 1100]] and q2.get('t45') == {'gain': 3.2, 'gateOn': True, 'floorDb': -56, 'endpointMs': 1100}
      and q2.get('id45') == 'auto' and q2.get('s45') == '🔄 자동 · 지금 주머니 모드 (-45dB)', str(q2.get('s45')))
check('quickjs: 🔄 자동 + ambientLevel(-35) → 시끄러운 곳 {1.4,true,-34,1100} · AND.setEarphoneTune(1.4,true,-34,1100) · auto 유지 · 상태에 시끄러운 곳',
      q2.get('c35') == [[1.4, True, -34, 1100]] and q2.get('t35') == {'gain': 1.4, 'gateOn': True, 'floorDb': -34, 'endpointMs': 1100}
      and q2.get('id35') == 'auto' and q2.get('s35') == '🔄 자동 · 지금 시끄러운 곳 (-35dB)', str(q2.get('s35')))
check('quickjs: 자동 문턱 경계 — ambient -50 → 주머니 · -40 → 시끄러운 곳(이상 포함) · onAmbient(-56) 직접 호출도 일반 값 적용',
      q2.get('a50') == [[3.2, True, -56, 1100]] and q2.get('t50')['gain'] == 3.2
      and q2.get('a40') == [[1.4, True, -34, 1100]] and q2.get('t40')['gain'] == 1.4
      and q2.get('d') == 'normal' and q2.get('idD') == 'auto'
      and q2.get('tD') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300})

q3 = J(r'''
__out = {};
var J37 = window.jb237, J39 = window.jb239;
/* 고정 프리셋(주머니) — ambient 이벤트는 아무것도 바꾸지 않는다 */
__els['v239BtnPocket']._l['click'][0]();
__tuneCalls.length = 0;
__jbOns['ambientLevel']({ event:'ambientLevel', db:-35 });
__out.fixT = J37.tune(); __out.fixCalls = __tuneCalls.slice(); __out.fixId = J39.preset(); __out.fixState = __els['v239PresetState'].textContent;
__out.fixAmb = J39.ambientDb();
/* 슬라이더 직접 조절 → custom (auto 탈출) */
__els['v239BtnAuto']._l['click'][0]();   /* auto (마지막 ambient -56 이 아니라 -35 → 시끄러운 곳 값이 될 수도) */
__els['v237Gain'].value = '2.2'; __tuneCalls.length = 0; J37.onGain();
__out.c1 = J39.preset(); __out.c1ls = __store['jb239_ear_preset_v1']; __out.c1state = __els['v239PresetState'].textContent;
__out.c1on = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
__out.c1t = J37.tune();
/* custom 상태에서 ambient 이벤트는 값을 건드리지 않는다 */
__tuneCalls.length = 0; __jbOns['ambientLevel']({ event:'ambientLevel', db:-35 });
__out.c1calls = __tuneCalls.slice(); __out.c1g = J37.tune().gain; __out.c1id = J39.preset();
/* 천장/체크박스/말끝대기 도 직접 움직이면 custom */
__els['v239BtnPocket']._l['click'][0]();
__els['v237FloorDb'].value = '-44'; J37.onFloor(); __out.cFloor = J39.preset();
__els['v239BtnPocket']._l['click'][0]();
__els['v237GateChk'].checked = false; J37.onGate(); __out.cGate = J39.preset(); __out.cGateT = J37.tune().gateOn;
__els['v239BtnNormal']._l['click'][0]();
__els['v237Endpoint'].value = '1200'; J37.onEndpoint(); __out.cEnd = J39.preset();
/* ↺ 기본값 복원 → normal */
__els['v239BtnPocket']._l['click'][0]();
__tuneCalls.length = 0; J37.reset();
__out.rT = J37.tune(); __out.rId = J39.preset(); __out.rLs = __store['jb239_ear_preset_v1']; __out.rState = __els['v239PresetState'].textContent;
__out.rCalls = __tuneCalls.slice();
__out.rOn = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
JSON.stringify(__out);
''')
check('quickjs: 고정 프리셋(주머니)일 때 ambientLevel(-35) → 튜닝값·프리셋 그대로 · AND.setEarphoneTune 호출 없음 · 마지막 ambient db 는 기억(-35)',
      q3.get('fixT') == {'gain': 3.2, 'gateOn': True, 'floorDb': -56, 'endpointMs': 1100}
      and q3.get('fixCalls') == [] and q3.get('fixId') == 'pocket'
      and q3.get('fixState') == '지금: 주머니 모드' and q3.get('fixAmb') == -35, str([q3.get('fixCalls'), q3.get('fixAmb')]))
check('quickjs: 슬라이더(증폭 2.2) 움직이면 → custom · jb239 에 custom 기록 · 버튼 모두 해제 · 상태 "지금: 직접 조절" · 값은 2.2 유지',
      q3.get('c1') == 'custom' and q3.get('c1ls') == 'custom' and q3.get('c1state') == '지금: 직접 조절'
      and q3.get('c1on') == [False, False, False, False] and q3.get('c1t')['gain'] == 2.2, str(q3.get('c1state')))
check('quickjs: custom 상태에서 ambientLevel 이 와도 튜닝값·프리셋 변화 없음(자동 아님)',
      q3.get('c1calls') == [] and q3.get('c1g') == 2.2 and q3.get('c1id') == 'custom')
check('quickjs: 문턱(-44) · 소음 차단 토글 끔 · 말 끝 대기(1200) — 각각 움직이면 custom',
      q3.get('cFloor') == 'custom' and q3.get('cGate') == 'custom' and q3.get('cGateT') is False and q3.get('cEnd') == 'custom')
check('quickjs: ↺ 기본값 복원 → {1.8,true,-42,1300} · jb239 normal 로 복귀 · 일반 버튼만 on · 상태 "지금: 일반 모드"',
      q3.get('rT') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q3.get('rId') == 'normal' and q3.get('rLs') == 'normal' and q3.get('rState') == '지금: 일반 모드'
      and q3.get('rCalls') == [[1.8, True, -42, 1300]] and q3.get('rOn') == [True, False, False, False], str(q3)[:260])

q4 = J(r'''
__out = {};
var J37 = window.jb237, J39 = window.jb239;
function put(tuneObj, preset){ __store['jb237_ear_tune_v1'] = JSON.stringify(tuneObj); if(preset === undefined) delete __store['jb239_ear_preset_v1']; else __store['jb239_ear_preset_v1'] = preset; }
/* 1) 저장값 없음 + 값이 주머니와 일치 → 추론 pocket */
put({gain:3.2, gateOn:true, floorDb:-56, endpointMs:1100});
__out.i1 = J39.preset(); __out.i1ps = __store['jb239_ear_preset_v1']; J39.paint(); __out.i1state = __els['v239PresetState'].textContent;
__out.i1on = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
/* 2) 저장값이 틀림(normal) + 값은 noisy → noisy 로 바로잡음 */
put({gain:1.4, gateOn:true, floorDb:-34, endpointMs:1100}, 'normal');
__out.i2 = J39.preset(); __out.i2ps = __store['jb239_ear_preset_v1'];
/* 3) 값이 어떤 프리셋과도 다름 · 저장값 없음 → custom */
put({gain:2.0, gateOn:true, floorDb:-40, endpointMs:1200});
__out.i3 = J39.preset(); __out.i3ps = __store['jb239_ear_preset_v1']; J39.paint(); __out.i3state = __els['v239PresetState'].textContent;
/* 4) 저장값이 깨진 문자열 · 값은 주머니 → 값으로 추론 */
put({gain:3.2, gateOn:true, floorDb:-56, endpointMs:1100}, 'garbage!!!');
__out.i4 = J39.preset(); __out.i4ps = __store['jb239_ear_preset_v1'];
/* 5) 저장값 auto · 값이 주머니여도 auto 유지 · 상태 줄은 auto 표시 */
put({gain:3.2, gateOn:true, floorDb:-56, endpointMs:1100}, 'auto');
__out.i5 = J39.preset(); J39.paint(); __out.i5state = __els['v239PresetState'].textContent;
__out.i5on = ['v239BtnNormal','v239BtnPocket','v239BtnNoisy','v239BtnAuto'].map(function(id){ return __els[id].classList.contains('on'); });
/* 6) 망가진 jb237 + 쓰레기 jb239 → 기본값(normal)으로 안전하게 */
__store['jb237_ear_tune_v1'] = '{broken'; __store['jb239_ear_preset_v1'] = '###';
__out.i6t = J37.tune(); __out.i6 = J39.preset(); __out.i6ps = __store['jb239_ear_preset_v1'];
/* 7) 망가진 jb237 + jb239 auto → auto 유지 */
__store['jb237_ear_tune_v1'] = '{broken'; __store['jb239_ear_preset_v1'] = 'auto';
__out.i7 = J39.preset();
/* 복구 */
put({gain:1.8, gateOn:true, floorDb:-42, endpointMs:1300}, 'normal'); J39.paint();
__out.end = J39.preset();
JSON.stringify(__out);
''')
check('quickjs: 값 추론 — 저장값 없음 + 주머니 값 → pocket · 저장값 틀리면(값은 시끄러운 곳) → noisy 로 정정',
      q4.get('i1') == 'pocket' and q4.get('i1ps') == 'pocket' and q4.get('i1state') == '지금: 주머니 모드'
      and q4.get('i1on') == [False, True, False, False]
      and q4.get('i2') == 'noisy' and q4.get('i2ps') == 'noisy', str([q4.get('i1'), q4.get('i2')]))
check('quickjs: 어떤 프리셋과도 다르면 custom · 상태 "지금: 직접 조절" · 깨진 jb239 문자열이면 값으로 추론(pocket)',
      q4.get('i3') == 'custom' and q4.get('i3ps') == 'custom' and q4.get('i3state') == '지금: 직접 조절'
      and q4.get('i4') == 'pocket' and q4.get('i4ps') == 'pocket', str([q4.get('i3'), q4.get('i4')]))
check('quickjs: jb239 = auto → 값이 뭐든 auto 유지 · 자동 버튼만 on · 상태 "🔄 자동 · 지금 <마지막 ambient 로 고른 모드> (-35dB)"',
      q4.get('i5') == 'auto' and q4.get('i5on') == [False, False, False, True]
      and q4.get('i5state', '').startswith('🔄 자동 · 지금 ') and q4.get('i5state', '').endswith('(-35dB)'), q4.get('i5state'))
check('quickjs: 망가진 저장값(jb237 "{broken" · jb239 "###") → 던지지 않고 기본값 nnormal 로 · jb239 auto + 망가진 jb237 → auto 유지',
      q4.get('i6t') == {'gain': 1.8, 'gateOn': True, 'floorDb': -42, 'endpointMs': 1300}
      and q4.get('i6') == 'normal' and q4.get('i6ps') == 'normal' and q4.get('i7') == 'auto', str(q4.get('i6')))

q5 = J(r'''
__out = {};
var J37 = window.jb237, J39 = window.jb239, J21 = window.jb221;
/* 🎧 이어폰 마이크로 듣기 — 체크 → 켜짐 */
__btCalls.length = 0;
__els['v239BtMicChk'].checked = true; __els['v239BtMicChk']._l['change'][0]();
__out.on1 = J39.btMicOn(); __out.ls1 = __store['jb239_ear_btmic_v1']; __out.calls1 = __btCalls.slice();
__out.toast1 = __toasts[__toasts.length - 1]; __out.chk1 = __els['v239BtMicChk'].checked;
/* 프리셋을 눌러도 이어폰 마이크 토글은 그대로 */
__btCalls.length = 0; __els['v239BtnPocket']._l['click'][0]();
__out.afterPreset = __btCalls.slice(); __out.onAfterPreset = J39.btMicOn();
/* 시트 열기 → 저장값('1')으로 체크박스 그리고 네이티브에 다시 알린다 */
__els['v239BtMicChk'].checked = false; __btCalls.length = 0; J21.earSheetOpen();
__out.sheetChk = __els['v239BtMicChk'].checked; __out.sheetCalls = __btCalls.slice();
J21.earSheetClose();
/* 끄기 */
__els['v239BtMicChk'].checked = false; __btCalls.length = 0; __els['v239BtMicChk']._l['change'][0]();
__out.off1 = J39.btMicOn(); __out.ls0 = __store['jb239_ear_btmic_v1']; __out.calls0b = __btCalls.slice();
__out.toast0 = __toasts[__toasts.length - 1];
/* 저장값 없음 → 기본 꺼짐 */
delete __store['jb239_ear_btmic_v1']; __out.def = J39.btMicOn();
/* 영어로 바꾸면 라벨·안내도 영어(한글 0) */
uiLang = 'en'; J39.paint(); J39.paintBtMic();
__out.enHead = __els['v239PresetHead'].textContent; __out.enBt = __els['v239BtMicLab'].textContent; __out.enHint = __els['v239BtMicHint'].textContent;
__out.enLabs = [__els['v239BtnNormalLab'].textContent, __els['v239BtnPocketLab'].textContent, __els['v239BtnNoisyLab'].textContent, __els['v239BtnAutoLab'].textContent, __els['v239PresetState'].textContent].join('|');
uiLang = 'ko'; J39.paint(); J39.paintBtMic();
__out.koHead = __els['v239PresetHead'].textContent;
JSON.stringify(__out);
''')
check('quickjs: 🎧 이어폰 마이크로 듣기 켜기 → jb239_ear_btmic_v1 = 1 · AND.setEarphoneBtMic(true) · 토스트 · 체크 유지',
      q5.get('on1') is True and q5.get('ls1') == '1' and q5.get('calls1') == [True]
      and '이어폰 마이크로 듣기 켜짐' in (q5.get('toast1') or '') and q5.get('chk1') is True, str([q5.get('ls1'), q5.get('calls1')]))
check('quickjs: 프리셋을 눌러도 이어폰 마이크 토글 값·네이티브 호출은 그대로',
      q5.get('afterPreset') == [] and q5.get('onAfterPreset') is True)
check('quickjs: 시트 열기(v221EarSheetOpen) → 저장값 1 로 체크박스 다시 그리고 AND.setEarphoneBtMic(true) 동기화 (false 호출 없음)',
      q5.get('sheetChk') is True and q5.get('sheetCalls') == [True], str(q5.get('sheetCalls')))
check('quickjs: 끄기 → 저장 0 · AND.setEarphoneBtMic(false) · 꺼짐 토스트 · 저장값 없으면 기본 꺼짐',
      q5.get('off1') is False and q5.get('ls0') == '0' and q5.get('calls0b') == [False]
      and '이어폰 마이크로 듣기 꺼짐' in (q5.get('toast0') or '') and q5.get('def') is False)
check('quickjs: 영어로 바꾸면 🎚️ Sensitivity mode · 🔄 Auto · 🎧 Listen with the earphone mic (test) — 한글 0',
      q5.get('enHead') == '🎚️ Sensitivity mode'
      and q5.get('enBt') == '🎧 Listen with the earphone mic (test)'
      and not HANGUL.search(q5.get('enLabs', '')) and not HANGUL.search(q5.get('enHint', ''))
      and q5.get('koHead') == '🎚️ 감도 모드', q5.get('enHead'))

q6 = J(r'''
__out = {};
/* 🎧 이어폰 마이크로 듣기 — 시트 열기 전에 store 만 1 이면? 시트 열면 체크박스도 켜진다 */
var J39 = window.jb239, J21 = window.jb221;
__store['jb239_ear_btmic_v1'] = '1';
__els['v239BtMicChk'].checked = false;
__btCalls.length = 0;
J21.earSheetOpen();
__out.chk = __els['v239BtMicChk'].checked; __out.lastCall = __btCalls[__btCalls.length - 1];
J21.earSheetClose();
/* 마지막으로 프리셋 auto 상태로 ambient -45 → 주머니 값 */
__els['v239BtnAuto']._l['click'][0]();
__jbOns['ambientLevel']({ event:'ambientLevel', db:-45 });
__out.finalTune = window.jb237.tune(); __out.finalPreset = J39.preset(); __out.finalState = __els['v239PresetState'].textContent;
JSON.stringify(__out);
''')
check('quickjs: 저장값만 1 로 바꿔 두고 시트 열기 → 체크박스 켜짐 · AND.setEarphoneBtMic(true) 동기화',
      q6.get('chk') is True and q6.get('lastCall') is True)
check('quickjs: 마무리 — 자동 + ambient -45 → 주머니 값 · 프리셋 auto 유지 · 상태 "🔄 자동 · 지금 주머니 모드 (-45dB)"',
      q6.get('finalTune') == {'gain': 3.2, 'gateOn': True, 'floorDb': -56, 'endpointMs': 1100}
      and q6.get('finalPreset') == 'auto' and q6.get('finalState') == '🔄 자동 · 지금 주머니 모드 (-45dB)', str(q6.get('finalState')))

# ======================================================================
print('\n[⑥ 🧳 여행 전 필수 등록 — 라벨 · 여행 비서 펼침 목록(5단계) · 상태 배지]')
# ======================================================================
# --- 라벨: prepFolder 7개 국어 (여행 준비 → 여행 전 필수 등록) ---
m_pf = re.search(r"prepFolder:\{ko:'([^']*)', en:'([^']*)', ja:'([^']*)', zh:'([^']*)', th:'([^']*)', vi:'([^']*)', es:'([^']*)'\}", html)
prep_vals = dict(zip(LANGS, m_pf.groups())) if m_pf else {}
check('prepFolder 라벨 7개 국어 — 여행 전 필수 등록 / Before-trip essentials / 旅行前の必須登録 / 行前必办登记 / … (비한국어 한글 0)',
      prep_vals.get('ko') == '여행 전 필수 등록' and prep_vals.get('en') == 'Before-trip essentials'
      and prep_vals.get('ja') == '旅行前の必須登録' and prep_vals.get('zh') == '行前必办登记'
      and prep_vals.get('th') == 'สิ่งที่ต้องลงทะเบียนก่อนเดินทาง' and prep_vals.get('vi') == 'Bắt buộc đăng ký trước chuyến đi'
      and prep_vals.get('es') == 'Registro obligatorio antes del viaje'
      and not [lg for lg in LANGS if lg != 'ko' and HANGUL.search(prep_vals.get(lg, ''))], str(prep_vals)[:200])
check('#v205PrepLab 기본 글자 = 여행 전 필수 등록 · aria-label 은 v205ApplyLang 이 🧳 + prepFolder 로 설정 (그대로)',
      'id="v205PrepLab">여행 전 필수 등록<' in html and "v205T('prepFolder')" in func_src(html, 'v205ApplyLang')
      and "'🧳 ' + v205T('prepFolder')" in func_src(html, 'v205ApplyLang'))
man4 = re.findall(r"s4t: '4\. 🧳 ([^']*)'", html)
check('사용설명서 4번 제목 7개 국어 — 여행 전 필수 등록 / Before-trip essentials / 旅行前の必須登録 / 行前必办登记 / … (한국어 1 + 비한국어 6)',
      len(man4) == 7 and man4[0] == '여행 전 필수 등록' and man4[1] == 'Before-trip essentials'
      and man4[2] == '旅行前の必須登録' and man4[3] == '行前必办登记'
      and not [x for x in man4[1:] if HANGUL.search(x)], str(man4))
# --- 여행 비서 패널 안 펼침 목록 ---
panel239 = cut('<div id="v205PrepPanel" class="v209panel" aria-hidden="true">', '<div id="v210AirPanel" class="v209panel" aria-hidden="true">', html)
check('#v205PrepPanel 맨 위에 #v205PrepSteps · 아래에 🌐 웹 번역 브라우저(#v233WebTrBtn) 그대로',
      'id="v205PrepSteps"' in panel239 and 'id="v233WebTrBtn"' in panel239
      and panel239.find('id="v205PrepSteps"') < panel239.find('id="v233WebTrBtn"'))
check('옛 버튼 3개(#hubEntryBtn · #hubStayBtn · #hubVaultBtn)는 DOM 에 남기고 #aiTripRowV174 만 숨김(display:none)',
      '<div id="aiTripRowV174" style="display:none">' in panel239
      and all(('id="%s"' % x) in panel239 for x in ['hubEntryBtn', 'hubStayBtn', 'hubVaultBtn']))
check('#v205PrepFolder 안 타일 상태 배지 #v239PrepBadge(.v239prepbadge) — 기본 0/5 · 장식(aria-hidden)',
      re.search(r'id="v205PrepFolder">\s*<button[^>]*id="v205PrepToggle"[\s\S]*?</button>\s*<!--[^>]*-->\s*<span class="v239prepbadge" id="v239PrepBadge" aria-hidden="true">0/5</span>', html) is not None)
css239b = cut('/* v239 🧳 여행 전 필수 등록 — 여행 비서 패널 안 펼침 목록', '/* ==== /v238 ==== */', html)
check('CSS — #v205PrepSteps 표 · .v239prepbadge(모서리 배지) · .v239prepbadge.done(초록) · 360px 오프셋 · 펼침 max-height 1800px',
      '#v205PrepFolder.open #v205PrepPanel{max-height:1800px' in html
      and all(x in css239b for x in ['#v205PrepSteps{', '#v205PrepSteps .v238inhead{', '.v239prepbadge{', '.v239prepbadge.done{'])
      and '@media (max-width:360px){.v239prepbadge{right:calc(50% - 46px)}}' in css239b
      and '#v205PrepFolder{position:relative}' in css239b)
# --- v238 JS — 공용 렌더 · 펼침 목록 · 타일 배지 · 같은 클릭 처리 ---
V238_JS = cut('/* =====================================================================\n   v238 📋 여행 전 필수 등록', '</script>\n</body>', html)
check('v238 JS — v238StepsHtml(공용 5단계) · v238PaintInline(🧳 펼침 목록) · v238PaintPrepBadge(타일 배지) · window 내보내기',
      'function v238StepsHtml(st){' in V238_JS and 'function v238PaintInline(){' in V238_JS and 'function v238PaintPrepBadge(){' in V238_JS
      and 'window.v238PaintInline = v238PaintInline;' in V238_JS and 'window.v238PaintPrepBadge = v238PaintPrepBadge;' in V238_JS)
check('v238StepsHtml — 5단계(stepHtml 1→5) · v238PreTripPaint · v238PaintInline 둘 다 v238StepsHtml + tr(\'v238Count\') 사용',
      all(("stepHtml(%d, tr('v238Step%dName')" % (i, i)) in func_src(V238_JS, 'v238StepsHtml') for i in range(1, 6))
      and 'v238StepsHtml(st)' in func_src(V238_JS, 'v238PreTripPaint') and 'v238StepsHtml(st)' in func_src(V238_JS, 'v238PaintInline')
      and "tr('v238Count'" in func_src(V238_JS, 'v238PaintInline') and 'v238barfill' in func_src(V238_JS, 'v238PaintInline'))
pb = func_src(V238_JS, 'v238PaintPrepBadge')
check('v238PaintPrepBadge — 5/5 전엔 0/5(v238Count, 주황 배지) · 5/5 면 v239PrepTileDone(✅ 완료, .done 초록) · aria-label 도 상태 표시',
      'v239PrepBadge' in pb and "tr('v238Count'" in pb and "tr('v239PrepTileDone')" in pb and "'done'" in pb
      and "v239PrepTileNeed" in pb and 'aria-label' in pb)
_ref238 = V238_JS.split('window.v238PreTripRefresh = function')[1][:600] if 'window.v238PreTripRefresh = function' in V238_JS else ''
check('v238PreTripRefresh → v238PaintInline() + v238PaintPrepBadge() · v238ApplyLang → v238PaintInline() · v205PrepSet 열 때 → window.v238PaintInline()',
      'v238PaintInline()' in _ref238 and 'v238PaintPrepBadge()' in _ref238
      and 'v238PaintInline()' in V238_JS.split('window.v238ApplyLang = function')[1][:500]
      and "window.v238PaintInline()" in func_src(html, 'v205PrepSet'))
check('클릭 처리 공용 v238OnAct — #v238PreTripList 와 #v205PrepSteps 둘 다 연결 (data-v238-act passport/ticket/hotel/entry/visa/visaDone/visaUndo)',
      'function v238OnAct(ev){' in V238_JS and "list.addEventListener('click', v238OnAct)" in V238_JS
      and "inlList.addEventListener('click', v238OnAct)" in V238_JS and "gid('v205PrepSteps')" in V238_JS
      and all(("act === '%s'" % a) in V238_JS for a in ['passport', 'ticket', 'hotel', 'entry', 'visa', 'visaDone', 'visaUndo']))
check('v205ApplyLang → window.v238PaintPrepBadge() (언어 바꾸면 타일 배지 문구도) · 첫 로드 wire238 끝에 v238PaintInline()+v238PaintBanner()',
      'window.v238PaintPrepBadge()' in func_src(html, 'v205ApplyLang')
      and 'try{ v238PaintInline(); }catch(eInl0){}' in V238_JS)
# --- 단계 배지 문구 7개 국어 ---
V238_I18N_TXT = cut('  var V238_I18N = {', '\n  };', V238_JS)


def i18n_row(txt, key):
    m = re.search(r'\n    %s:\{([^\n]*)\},?[ \t]*\n' % re.escape(key), txt)
    if not m:
        return {}
    d = {}
    for lg in LANGS:
        mm = re.search(r"(?:^|[,{ ])%s:'((?:[^'\\]|\\.)*)'" % lg, m.group(1))
        if mm:
            d[lg] = mm.group(1)
    return d


b_done = i18n_row(V238_I18N_TXT, 'v238DoneBadge')
b_todo = i18n_row(V238_I18N_TXT, 'v238TodoBadge')
b_tdone = i18n_row(V238_I18N_TXT, 'v239PrepTileDone')
b_tneed = i18n_row(V238_I18N_TXT, 'v239PrepTileNeed')
check('단계 배지 문구 7개 국어 — ✅ 등록됨 / ✅ Registered / ✅ 登録済み / ✅ 已登记 … · 📝 등록 필요 / 📝 Register now / 📝 登録が必要 …',
      b_done.get('ko') == '✅ 등록됨' and b_done.get('en') == '✅ Registered' and b_done.get('ja') == '✅ 登録済み'
      and b_done.get('zh') == '✅ 已登记' and b_done.get('th') == '✅ ลงทะเบียนแล้ว' and b_done.get('vi') == '✅ Đã đăng ký' and b_done.get('es') == '✅ Registrado'
      and b_todo.get('ko') == '📝 등록 필요' and b_todo.get('en') == '📝 Register now' and b_todo.get('ja') == '📝 登録が必要'
      and not [lg for lg in LANGS if lg != 'ko' and (HANGUL.search(b_done.get(lg, '')) or HANGUL.search(b_todo.get(lg, '')))],
      str([b_done.get('ko'), b_todo.get('ko')]))
check('타일 배지 문구 7개 국어 — ✅ 완료(5/5) · 등록 필요 {n}/5 (비한국어 한글 0)',
      b_tdone.get('ko') == '✅ 완료' and b_tdone.get('en') == '✅ Done' and b_tdone.get('ja') == '✅ 完了'
      and b_tneed.get('ko') == '등록 필요 {n}/5' and b_tneed.get('en') == 'Register now {n}/5'
      and all(b_tneed.get(lg) and b_tdone.get(lg) for lg in LANGS)
      and not [lg for lg in LANGS if lg != 'ko' and (HANGUL.search(b_tdone.get(lg, '')) or HANGUL.search(b_tneed.get(lg, '')))])
check('배지 색 — .v238badge.todo 주황 강조 · .v238badge.done 초록 유지 · 클래스 이름 그대로',
      '.v238badge.todo{background:rgba(245,158,11,.20);color:#9a5b00;border:1px solid #f59e0b}' in html
      and '.v238badge.done{background:rgba(47,163,107,.18);color:#1b7f52;border:1px solid #2FA36B}' in html
      and 'v238badge done' in V238_JS and 'v238badge todo' in V238_JS)

# --- quickjs: 펼침 목록 · 배지 · 새로고침 · 클릭 처리 ---
MOCK2 = r"""
var __mkC = function(){ var set={}; return { add:function(c){ set[c]=1; }, remove:function(c){ delete set[c]; }, contains:function(c){ return !!set[c]; }, toggle:function(c,on){ if(on === undefined) on=!set[c]; if(on) set[c]=1; else delete set[c]; return !!on; } }; };
var __toasts = [];
function toast(m){ __toasts.push(String(m)); }
function __mkEl2(id){
  return { id:id, style:{}, _l:{}, _attrs:{}, classList:__mkC(), hidden:false, innerHTML:'', textContent:'', value:'', title:'',
    addEventListener:function(t,f){ (this._l[t] = this._l[t] || []).push(f); },
    setAttribute:function(k,v){ this._attrs[k]=String(v); },
    getAttribute:function(k){ return this._attrs[k] != null ? this._attrs[k] : null; },
    focus:function(){}, scrollIntoView:function(){}, querySelector:function(){ return null; }, querySelectorAll:function(){ return []; } };
}
var __els = {};
function __el2(id){ if(!__els[id]) __els[id]=__mkEl2(id); return __els[id]; }
['v238PreTripBanner','v238BannerTitle','v238BannerSub','v238PreTripModal','v238PreTripBack','v238PreTripTitle','v238PreTripCount',
 'v238PreTripClose','v238PreTripSub','v238PreTripBar','v238PreTripBarFill','v238PreTripList','v238PreTripFoot',
 'v205PrepSteps','v239PrepBadge','v205PrepToggle','v205PrepFolder','v205PrepPanel',
 'ai238CardTrial','ai238CardKey','ai238KeyPane','ai238AdvBox','ai238AdvToggle','ai238Head','ai238TrialT','ai238TrialD','ai238KeyT','ai238KeyD',
 'ai238GetKeyBtn','ai238Step1','ai238Step2','ai238Step3','ai238AdvHint','aiProviderSel'].forEach(__el2);
__els['v238PreTripModal'].hidden = true;
var __store = {};
var localStorage = { getItem:function(k){ return __store[k]==null ? null : __store[k]; }, setItem:function(k,v){ __store[k]=String(v); }, removeItem:function(k){ delete __store[k]; } };
var document = { getElementById:function(id){ return __els[id] || null; }, body:{ classList:__mkC() },
  addEventListener:function(t,f){ (this._l = this._l || {})[t] = f; }, _l:{} };
var window = { jb215:{ i18n:{}, run:function(){ return true; } }, jb238TrialLocked:function(){ return false; } };
window.__els = __els; window.__store = __store; window.__toasts = __toasts;
/* v205PrepSet 이 쓰는 v205El — 요소 3개 매핑 */
function v205El(id){ return { v205PrepFolder:__els['v205PrepFolder'], v205PrepToggle:__els['v205PrepToggle'], v205PrepPanel:__els['v205PrepPanel'] }[id] || null; }
"""
ctx2 = quickjs.Context()
ctx2.eval(MOCK2)
ctx2.eval("window.v205PrepSet = " + func_src(html, 'v205PrepSet').replace('function v205PrepSet(', 'function(', 1) + ";")
ctx2.eval(V238_JS)

r0 = json.loads(ctx2.eval(r"""
var O = window.__els, out = {};
out.steps = (O.v205PrepSteps.innerHTML.split('data-v238-step=').length - 1);
out.todo = (O.v205PrepSteps.innerHTML.split('v238badge todo').length - 1);
out.done = (O.v205PrepSteps.innerHTML.split('v238badge done').length - 1);
out.todoTxt = O.v205PrepSteps.innerHTML.indexOf('📝 등록 필요') >= 0;
out.acts = (O.v205PrepSteps.innerHTML.split('data-v238-act=').length - 1);
out.actTxt = ['passport','ticket','hotel','entry','visa','visaDone'].every(function(a){ return O.v205PrepSteps.innerHTML.indexOf('data-v238-act="' + a + '"') >= 0; });
out.has0 = O.v205PrepSteps.innerHTML.indexOf('0/5') >= 0;
out.badge = O.v239PrepBadge.textContent;
out.badgeDone = O.v239PrepBadge.classList.contains('done');
out.tileAria = O.v205PrepToggle.getAttribute('aria-label');
window.v238PreTripPaint();
out.modalList = (O.v238PreTripList.innerHTML.split('data-v238-step=').length - 1);
out.same = O.v238PreTripList.innerHTML.length > 100 && O.v205PrepSteps.innerHTML.indexOf(O.v238PreTripList.innerHTML) >= 0;
JSON.stringify(out);
"""))
check('quickjs: 첫 상태 — 펼침 목록에 5단계 · 미등록 배지 5개(📝 등록 필요) · 열기 버튼(passport·ticket·hotel·entry·visa·visaDone) · 0/5 · 타일 배지 "0/5"(.done 아님)',
      r0['steps'] == 5 and r0['todo'] == 5 and r0['done'] == 0 and r0['todoTxt'] is True
      and r0['acts'] == 6 and r0['actTxt'] is True and r0['has0'] is True and r0['badge'] == '0/5' and r0['badgeDone'] is False, str(r0)[:300])
check('quickjs: 타일 aria-label 에 상태 표시 — "🧳 여행 전 필수 등록 · 등록 필요 0/5" · 모달 목록도 5단계 · 펼침 목록과 같은 단계 카드',
      r0['tileAria'] == '🧳 여행 전 필수 등록 · 등록 필요 0/5' and r0['modalList'] == 5 and r0['same'] is True,
      str(r0['tileAria']))

r1 = json.loads(ctx2.eval(r"""
var O = window.__els, out = {};
window.__store['jb169_vault_meta_v1'] = JSON.stringify({
  passport:{ nat:'KOR', no:'M12345678', exp:'2030-01-01' },
  ticket:{ flight:'KE660', date:'2027-03-01', from:'ICN', to:'BKK' },
  hotels:[ { id:'h1', name:'Bangkok Riverside Hotel', addr:'123 Riverside', date:'2027-03-01', day:1 } ],
  entryDocs:[ { id:'d2', title:'Thailand TDAC QR', kind:'qr', name:'qr.png' } ]
});
window.v238PreTripRefresh();
out.done = (O.v205PrepSteps.innerHTML.split('v238badge done').length - 1);
out.todo = (O.v205PrepSteps.innerHTML.split('v238badge todo').length - 1);
out.doneTxt = O.v205PrepSteps.innerHTML.indexOf('✅ 등록됨') >= 0;
out.cnt = O.v205PrepSteps.innerHTML.indexOf('4/5') >= 0;
out.bar = O.v205PrepSteps.innerHTML.indexOf('width:80%') >= 0;
out.badge = O.v239PrepBadge.textContent;
out.badgeDone = O.v239PrepBadge.classList.contains('done');
out.aria = O.v205PrepToggle.getAttribute('aria-label');
/* 타일 열기 → 최신 상태로 다시 그려진다 (그 사이 저장값이 바뀐 경우) */
__store['jb169_vault_meta_v1'] = JSON.stringify({ passport:{ nat:'KOR', no:'M12345678', exp:'2030-01-01' } });
out.open1 = window.v205PrepSet(true);
out.panelOpen = O.v205PrepPanel.classList.contains('open');
out.afterOpenDone = (O.v205PrepSteps.innerHTML.split('v238badge done').length - 1);
out.afterOpenTodo = (O.v205PrepSteps.innerHTML.split('v238badge todo').length - 1);
out.afterOpenBadge = O.v239PrepBadge.textContent;
out.afterOpenCnt = O.v205PrepSteps.innerHTML.indexOf('1/5') >= 0;
/* 5/5 — 비자 확인 완료(전부 채운 뒤 visaDone 클릭과 같은 경로) */
__store['jb169_vault_meta_v1'] = JSON.stringify({ passport:{ nat:'KOR', no:'M1', exp:'2030-01-01' }, ticket:{ flight:'KE660' },
  hotels:[ { id:'h1', name:'Hotel', date:'2027-03-01', day:1 } ], entryDocs:[ { id:'d1', title:'QR', kind:'qr' } ] });
window.v238MarkVisa(true);
out.done5 = (O.v205PrepSteps.innerHTML.split('v238badge done').length - 1);
out.todo5 = (O.v205PrepSteps.innerHTML.split('v238badge todo').length - 1);
out.badge5 = O.v239PrepBadge.textContent;
out.badge5Done = O.v239PrepBadge.classList.contains('done');
out.bar5 = O.v205PrepSteps.innerHTML.indexOf('width:100%') >= 0;
out.cnt5 = O.v205PrepSteps.innerHTML.indexOf('5/5') >= 0;
out.aria5 = O.v205PrepToggle.getAttribute('aria-label');
/* 펼침 목록 클릭 위임 — visaUndo → 4/5 로 돌아온다 */
var node = { getAttribute:function(k){ return k === 'data-v238-act' ? 'visaUndo' : null; }, parentNode:null };
O.v205PrepSteps._l['click'][0]({ target:node });
out.afterUndoBadge = O.v239PrepBadge.textContent;
out.afterUndoDone = (O.v205PrepSteps.innerHTML.split('v238badge done').length - 1);
out.afterUndoTodo = (O.v205PrepSteps.innerHTML.split('v238badge todo').length - 1);
/* 영어로 바꾸면 배지 문구도 영어 (한글 0) */
__store['ui_lang_v1'] = 'en';
window.v238ApplyLang();
out.enHtml = O.v205PrepSteps.innerHTML;
out.enBadge = O.v239PrepBadge.textContent;
out.enAria = O.v205PrepToggle.getAttribute('aria-label');
__store['ui_lang_v1'] = 'ko';
window.v238ApplyLang();
out.koBadge = O.v239PrepBadge.textContent;
JSON.stringify(out);
"""))
check('quickjs: 저장소 4개 완료 → v238PreTripRefresh 가 펼침 목록·타일 배지 모두 갱신 — 완료 4(✅ 등록됨) · 미등록 1(📝 등록 필요) · 4/5 · 막대 80%',
      r1['done'] == 4 and r1['todo'] == 1 and r1['doneTxt'] is True and r1['cnt'] is True and r1['bar'] is True,
      str([r1['done'], r1['todo'], r1['cnt'], r1['bar']]))
check('quickjs: 타일 배지 4/5 (주황, .done 아님) · aria-label "🧳 여행 전 필수 등록 · 등록 필요 4/5"',
      r1['badge'] == '4/5' and r1['badgeDone'] is False and r1['aria'] == '🧳 여행 전 필수 등록 · 등록 필요 4/5',
      str([r1['badge'], r1['aria']]))
check('quickjs: 🧳 타일 열기(v205PrepSet(true)) → 패널 open · 그때 펼침 목록을 최신 상태(1/5)로 다시 그린다 · 배지도 1/5',
      r1['open1'] is True and r1['panelOpen'] is True and r1['afterOpenDone'] == 1 and r1['afterOpenTodo'] == 4
      and r1['afterOpenBadge'] == '1/5' and r1['afterOpenCnt'] is True, str([r1['afterOpenDone'], r1['afterOpenBadge']]))
check('quickjs: 5/5 (비자 확인 완료) → 펼침 목록 완료 배지 5 · 미등록 0 · 100% · 타일 배지 "✅ 완료" + .done(초록) · aria-label "… · ✅ 완료"',
      r1['done5'] == 5 and r1['todo5'] == 0 and r1['badge5'] == '✅ 완료' and r1['badge5Done'] is True
      and r1['bar5'] is True and r1['cnt5'] is True and r1['aria5'] == '🧳 여행 전 필수 등록 · ✅ 완료',
      str([r1['badge5'], r1['aria5']]))
check('quickjs: 펼침 목록 클릭(visaUndo) → 같은 v238OnAct 가 처리해 4/5 · 완료 4 · 미등록 1 로 돌아온다',
      r1['afterUndoBadge'] == '4/5' and r1['afterUndoDone'] == 4 and r1['afterUndoTodo'] == 1,
      str([r1['afterUndoBadge'], r1['afterUndoDone'], r1['afterUndoTodo']]))
check('quickjs: 영어로 바꾸면 펼침 목록·타일 배지 문구도 영어 — Registered / Register now / Done · 한글 0',
      'Register now' in (r1['enHtml'] or '') and not HANGUL.search(r1['enHtml'] or '')
      and r1['enBadge'] == '4/5' and 'Register now 4/5' in (r1['enAria'] or '')
      and 'Before-trip essentials' in (r1['enAria'] or '') and r1['koBadge'] == '4/5', str(r1['enAria']))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED: ' + ', '.join(fails[:20]))
    sys.exit(1)
print('v239 모든 검사 통과 ✅')
