# -*- coding: utf-8 -*-
"""v170 검사 — 📷 사진 번역 인쇄 스타일(배경색 자동 추출 · 겹침 방지 · 초고속 배치 번역)

원준성 님 요청(2026-12-16)
  "번역된거야. 깔끔하지" (종이에 원래 인쇄된 것처럼 보이는 참고 스크린샷)
  "글자가 작아져도 되니 겹치면 안돼 글자 위치에 그대로 번역되는게 중요한거 같아"
  "그리고 번역 속도"

검사하는 것
  ① 정적 — 배경색 샘플링(getImageData · 중앙값/이상치 제외 평균) · 밝기 대비 글자색(inkFor)
  ② 정적 — 폰트 자동 축소(최소 8px) · 박스 안 클리핑 · 인접 박스 겹침 제거 · 실패 시 원문 유지 제거
  ③ 정적 — 배치 번역(구분자 [[1]] … 1회 요청 · 실패 시에만 개별 폴백) · 사진 전처리 1400px
  ④ 정적 — 한 손가락 길게 눌러 원본 보기(peek) 유지 · AI Vision(tr 사전 번역·box 그대로) 흐름
  ⑤ 실행 — 밝은 종이/어두운 바탕 배경색 샘플링과 글자색 대비
  ⑥ 실행 — 긴 번역문 자동 축소·줄바꿈·박스 높이 안에 딱 맞춤(8px 최소 · 넘치면 …)
  ⑦ 실행 — 겹치는 박스 de-overlap 후 서로 안 겹침 · photoPaintItem 이 박스 안에만 덮고 그림
  ⑧ 실행 — translatePhotoBlocks 배치 1회 호출 · 실패 시 개별 폴백 · AI 가 이미 번역한 문단은 건너뜀
  ⑨ 버전(170 / 1.7.0) · index.html == assets/index.html · 문법

  python3 tests/v170_photo_print_style.py [index.html 경로]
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
CSS = html[html.index('<style>'):html.index('</style>')]
ASSETS = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets', 'index.html')

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-36s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-36s %s' % (name, detail))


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


print('\n[① 정적 — 배경색 자동 추출 · 밝기 대비 글자색]')
BG = func_src(html, 'photoBgSample')
INK = func_src(html, 'inkFor')
PLAN = func_src(html, 'photoPlanParagraph')
PAINT = func_src(html, 'photoPaintItem')
DEOV = func_src(html, 'photoDeoverlapRects')
PREP = func_src(html, 'photoPrepareRects')
RECT = func_src(html, 'photoItemRect')
BATCH = func_src(html, 'photoBatchTranslate')
PACK = func_src(html, 'photoBatchPack')
PARSE = func_src(html, 'photoBatchParse')
FALLB = func_src(html, 'photoBatchFallback')
TPB = func_src(html, 'translatePhotoBlocks')
HANDLE = func_src(html, 'handlePhotoFile')
AIREAD = func_src(html, 'aiPhotoBlocks')

check('const_fit_min', 'var PHOTO_FIT_MIN = 8;' in html, '최소 글자 크기 8px')
m = re.search(r'var PHOTO_TR_MAX_DIM = (\d+);', html)
check('const_max_dim', bool(m) and 1280 <= int(m.group(1)) <= 1440,
      '사진 전처리 긴 변 %s px' % (m.group(1) if m else '?'))
check('const_batch_chars', 'var PHOTO_BATCH_CHARS = ' in html, '배치 글자 수 상한')
check('bg_getimagedata', 'ctx.getImageData(' in BG, 'getImageData 로 픽셀 샘플링')
check('bg_ring', 'edge > 2' in BG and 'x - pad' in BG, '박스 테두리·주변 고리만 샘플링(글자 속 제외)')
check('bg_median', 'function med(' in BG and '.sort(' in BG, '채널별 중앙값')
check('bg_outlier', 'tol' in BG and 'Math.abs(rs[k] - mr)' in BG, '중앙값에서 먼 이상치 제외')
check('bg_mean', 'Math.round(sr / n)' in BG, '이상치 뺀 평균색')
check('bg_rgb', "'rgb(' +" in BG, 'rgb() 배경색 반환')
check('bg_canvas_el', "typeof ctx.getContext === 'function'" in BG, '캔버스 요소 → 2d 컨텍스트 변환')
check('ink_light_dark', "'#111111'" in INK and "'#ffffff'" in INK and 'lum > 0.4' in INK,
      '밝은 배경→어두운 글씨 · 어두운 배경→흰 글씨')
check('ink_luminance', '0.2126' in INK and 'Math.pow' in INK, 'sRGB 상대 휘도')
check('paint_uses_bg_sample', 'photoBgSample(sctx' in PAINT and 'inkFor(item.bg)' in PAINT,
      'photoPaintItem 이 photoBgSample·inkFor 사용')

print('\n[② 정적 — 겹침 방지(자동 축소 8px · 클리핑 · de-overlap)]')
check('plan_min_8', 'PHOTO_FIT_MIN' in PLAN and 'minSize' in PLAN, '최소 8px 까지 축소')
check('plan_shrink', 'size * 0.92' in PLAN, '넘치면 0.92배씩 줄임')
check('plan_wrap', 'wrapForWidth(ctx, textS, tw)' in PLAN, '박스 폭에 맞춰 줄바꿈')
check('plan_height_fit', 'lines.length * lineH <= hMax + 0.5' in PLAN, '줄 수 × 줄 높이 ≤ 박스 높이')
check('plan_truncate', 'truncated' in PLAN and '…' in PLAN, '8px 에서도 넘치면 …로 줄여 박스 안에')
check('paint_no_bail', 'if(!plan.fits) return false' not in PAINT and '* 0.62' not in PAINT,
      '안 들어간다고 원문을 남기지 않는다(작아져도 그린다)')
check('paint_clip_text', PAINT.index('ctx.clip()') < PAINT.index('photoDrawPlan(')
      and PAINT.index('ctx.save()') < PAINT.index('ctx.clip()'), '덮기·글자 모두 같은 클립 안')
check('paint_own_box', 'var box = { x: fx, top: fy, bottom: fy + fh' in PAINT
      and 'photoItemBounds' not in PAINT, '자기 박스(rect) 안에서만 맞춤·그림')
check('deoverlap_called', 'photoDeoverlapRects(items, W, H)' in PREP, '그리기 전 겹침 보정')
check('deoverlap_cut', 'lW * ra.h >= ra.w * vH' in DEOV and 'ra.w = lW' in DEOV
      and 'ra.h = vH' in DEOV, '겹친 띠를 남는 면적이 큰 쪽으로 잘라 냄')
check('rect_ai_box', 'item.ai && lines.length === 1' in RECT, 'AI Vision 문단 box 를 그대로 사용')

print('\n[③ 정적 — 초고속 배치 번역 · 전처리 리사이즈]')
check('tpb_uses_batch', 'photoBatchTranslate(texts, from, to)' in TPB, 'translatePhotoBlocks → 배치 1회')
check('tpb_no_old_conc', 'while(active < PHOTO_TR_CONC' not in TPB and 'runOne' not in TPB,
      '순차/4개 병렬 개별 호출 제거')
check('batch_markers', '[[\' + (i + 1) + \']] ' in PACK, '구분자 [[1]] [[2]] … 로 묶음')
check('batch_parse', '\\[\\[\\s*(\\d+)\\s*\\]\\]' in PARSE and 'return null' in PARSE,
      '번호표를 잘라 번역문 배열로 · 빠지면 실패')
check('batch_single_call', 'Promise.all(chunks.map(runChunk))' in BATCH
      and "translateQ(joined, from, to)" in BATCH, '한 번의 translateQ(묶음) 호출')
check('batch_fallback', '.catch(function()' in BATCH and 'photoBatchFallback' in BATCH,
      '실패할 때만 개별 폴백')
check('fallback_conc', 'PHOTO_TR_CONC' in FALLB, '폴백은 4개 병렬')
check('resize_1400', 'resizePhoto(file, photoRotDeg, { maxDim: PHOTO_TR_MAX_DIM' in HANDLE,
      '사진 번역 전처리 긴 변 1400px')

print('\n[④ 정적 — 길게 눌러 원본 보기 유지 · AI Vision 흐름]')
check('peek_gesture', 'function showPeek(' in html and 'showPeek(true)' in html
      and 'showPeek(false)' in html and '}, 150);' in html, '한 손가락 길게 눌러(150ms) 원본 보기')
check('peek_css', '.photoview.peek #photoCanvas' in CSS, 'peek 때 캔버스 숨김 CSS')
check('peek_touch_done', 'touchDone' in html and '손가락을 떼었을 때만 번역으로 돌아간다' in html,
      '떼면 번역으로 복귀')
check('ai_tr_pre', "if(b.tr && b.tr !== src){ b.failed = false; report(b, i); continue; }" in TPB,
      'AI Vision 이 이미 번역한 문단은 번역 요청 생략')
check('ai_blocks_keep', "tr: tr" in AIREAD and 'x: x, y: y, w: bw, h: bh' in AIREAD,
      'AI Vision 블록 = 원문·번역·box 좌표 유지')
FULL = func_src(html, 'runFullPhotoTranslate')
PART = func_src(html, 'runPartialPhotoTranslate')
check('flow_device_first', 'var read = deviceRead().catch' in FULL
      and FULL.index('deviceRead().catch') < FULL.index('aiPhotoBlocks(photoBase.dataUrl'),
      '전체번역 = 위치가 정확한 기기 OCR 먼저 · AI Vision 은 실패 시 폴백')
check('flow_partial_device_first', 'ocrPhotoBlocks(cropUrl' in PART
      and PART.index('ocrPhotoBlocks(cropUrl') < PART.index('aiPhotoBlocks(cropUrl'),
      '부분번역도 기기 OCR 먼저 · AI Vision 폴백')

# ======================================================================
# ⑤ 실행 — quickjs 로 실제 함수 실행
# ======================================================================
CONSTS = html[html.index('var PHOTO_LINE_OVERLAP'):html.index('var photoOcrCache = null;')]
FUNCS = [func_src(html, n) for n in [
    'photoFont', 'photoLineStats', 'photoHasLetters',
    'photoBatchPack', 'photoBatchParse', 'photoBatchFallback', 'photoBatchTranslate',
    'translatePhotoBlocks',
    'photoParaPitch', 'photoPagePitch', 'photoItemRect', 'photoRectIntersect',
    'photoDeoverlapRects', 'photoPrepareRects',
    'photoPlanParagraph', 'photoDrawPlan', 'photoPaintItem',
    'photoBgSample', 'dominantColor', 'inkFor', 'roundRect', 'wrapForWidth',
]]

HARNESS = r'''
function mkCtx(){
  var c = { font:'', fillStyle:'', textAlign:'', textBaseline:'', ops:[] };
  c.save = function(){ c.ops.push(['save']); };
  c.restore = function(){ c.ops.push(['restore']); };
  c.clip = function(){ c.ops.push(['clip']); };
  c.beginPath = function(){}; c.moveTo = function(){}; c.arcTo = function(){}; c.closePath = function(){};
  c.fillRect = function(x,y,w,h){ c.ops.push(['fillRect', x, y, w, h, c.fillStyle]); };
  c.fillText = function(t,x,y){ c.ops.push(['fillText', String(t), x, y, c.fillStyle, c.font]); };
  c.measureText = function(t){
    var m = /(\d+(?:\.\d+)?)px/.exec(c.font);
    var px = m ? parseFloat(m[1]) : 10, w = 0, s = String(t == null ? '' : t);
    for(var i = 0; i < s.length; i++) w += (s.charCodeAt(i) > 255 ? 0.95 : 0.55) * px;
    return { width: w };
  };
  return c;
}
// 간단한 픽셀 그림 — 배경색 위에 사각형 marks 를 칠한다
function mkSrc(W, H, base, marks){
  var data = new Uint8Array(W * H * 4);
  function put(x, y, rgb){
    if(x < 0 || y < 0 || x >= W || y >= H) return;
    var i = (y * W + x) * 4;
    data[i] = rgb[0]; data[i+1] = rgb[1]; data[i+2] = rgb[2]; data[i+3] = 255;
  }
  for(var y = 0; y < H; y++) for(var x = 0; x < W; x++) put(x, y, base);
  for(var k = 0; k < (marks || []).length; k++){
    var m = marks[k];
    for(var yy = m.y; yy < m.y + m.h; yy++) for(var xx = m.x; xx < m.x + m.w; xx++) put(xx, yy, m.rgb);
  }
  return { getImageData:function(x, y, w, h){
    x = Math.max(0, x|0); y = Math.max(0, y|0); w = Math.max(1, w|0); h = Math.max(1, h|0);
    if(x + w > W) w = W - x; if(y + h > H) h = H - y;
    var out = new Uint8Array(w * h * 4);
    for(var yy = 0; yy < h; yy++) for(var xx = 0; xx < w; xx++){
      var si = ((y + yy) * W + (x + xx)) * 4, di = (yy * w + xx) * 4;
      out[di] = data[si]; out[di+1] = data[si+1]; out[di+2] = data[si+2]; out[di+3] = 255;
    }
    return { data: out };
  } };
}
function parseRgb(s){
  var m = /rgb\((\d+),(\d+),(\d+)\)/.exec(String(s || ''));
  return m ? [+m[1], +m[2], +m[3]] : null;
}
'''

JS1 = '\n'.join([
    HARNESS, CONSTS, '\n'.join(FUNCS),
    r'''
var r = {};

/* ---- ⑤ 배경색 샘플링 ---- */
/* 베이지 종이(230,215,195) 위 글자 상자: 안쪽에 어두운 글자 + 흰 티끌(이상치) 1개 */
var marks = [
  { x:30, y:26, w:12, h:12, rgb:[30,30,30] },     // 글자 획
  { x:44, y:26, w:12, h:12, rgb:[30,30,30] },
  { x:20, y:20, w:2, h:2, rgb:[255,255,255] },    // 박스 가장자리 흰 이상치
  { x:20, y:50, w:2, h:2, rgb:[250,250,250] }     // 바깥 고리 흰 이상치
];
var sctx = mkSrc(120, 80, [230,215,195], marks);
var bg = photoBgSample(sctx, 20, 22, 60, 22, 120, 80);
r.bg_light = bg;
var L = parseRgb(bg);
r.bg_light_ok = !!L && Math.abs(L[0]-230) <= 8 && Math.abs(L[1]-215) <= 8 && Math.abs(L[2]-195) <= 8;
r.ink_light = inkFor(bg);

/* 전체번역 경로처럼 캔버스 '요소'를 그대로 넘겨도 2d 컨텍스트로 읽어야 한다 */
var wrapCanvas = { getContext:function(){ return sctx; } };
var bgEl = photoBgSample(wrapCanvas, 20, 22, 60, 22, 120, 80);
r.bg_el = bgEl;
var L3 = parseRgb(bgEl);
r.bg_el_ok = !!L3 && Math.abs(L3[0]-230) <= 8 && Math.abs(L3[1]-215) <= 8 && Math.abs(L3[2]-195) <= 8;

/* 어두운 바탕(20,25,35) 위 밝은 글자 */
var sctx2 = mkSrc(120, 80, [20,25,35], [{ x:30, y:28, w:30, h:10, rgb:[245,245,245] }]);
var bg2 = photoBgSample(sctx2, 20, 22, 60, 22, 120, 80);
r.bg_dark = bg2;
var L2 = parseRgb(bg2);
r.bg_dark_ok = !!L2 && Math.abs(L2[0]-20) <= 8 && Math.abs(L2[1]-25) <= 8 && Math.abs(L2[2]-35) <= 8;
r.ink_dark = inkFor(bg2);

/* ---- ⑤-2 밝기 대비 글자색 ---- */
r.ink_white = inkFor('rgb(255,255,255)');
r.ink_black = inkFor('rgb(0,0,0)');
r.ink_paper = inkFor('rgb(238,228,212)');
r.ink_navy = inkFor('rgb(25,45,95)');
r.ink_hex = inkFor('#f4f1ea');
r.ink_mid = inkFor('rgb(120,120,120)');

/* ---- ⑥ 폰트 자동 축소·줄바꿈·박스 맞춤 ---- */
var ctx = mkCtx();
function mkItem(txt, lines, w, h){
  return { text:txt, q:txt, tr:txt, lines:lines, h:h, x:0, y:0, w:w };
}
var it1 = mkItem('Hello', [{x:0,y:0,w:100,h:18}], 100, 22);
var b1 = { x:0, top:0, bottom:24, w:100, h:24 };
var p1 = photoPlanParagraph(ctx, '안녕하세요', b1, it1);
r.p_fit = p1.fits; r.p_trunc1 = p1.truncated; r.p_size1 = p1.size;
r.p_h1 = p1.lines.length * p1.lineH; r.p_lines1 = p1.lines.length;

/* 살짝 긴 글 — 줄바꿈으로 들어가되 크기 유지 또는 축소 */
var p2 = photoPlanParagraph(ctx, '주요 내용을 이 순서대로 확인하세요', b1, it1);
r.p2_fits_or_trunc = (p2.fits === true) || (p2.truncated === true);
r.p2_h = p2.lines.length * p2.lineH;
r.p2_wmax = 0;
ctx.font = photoFont(p2.size, p2.weight);
for(var i = 0; i < p2.lines.length; i++){
  var ww = ctx.measureText(p2.lines[i]).width;
  if(ww > r.p2_wmax) r.p2_wmax = ww;
}
r.p2_tw = p2.tw;
r.p2_size = p2.size;

/* 아주 긴 글 — 8px 까지 줄이고 그래도 넘치면 … */
var longTxt = '이것은 아주 긴 번역문입니다 건물의 구조와 설계 도면 그리고 시공 계획을 꼼꼼히 확인해야 합니다 ';
longTxt = longTxt + longTxt + longTxt + longTxt;
var p3 = photoPlanParagraph(ctx, longTxt, b1, it1);
r.p3_size = p3.size;
r.p3_h = p3.lines.length * p3.lineH;
r.p3_hmax = 24;
r.p3_trunc = p3.truncated;
r.p3_last = p3.lines[p3.lines.length - 1];
ctx.font = photoFont(p3.size, p3.weight);
r.p3_last_w = ctx.measureText(p3.lines[p3.lines.length - 1]).width;
r.p3_tw = p3.tw;
r.p3_fits = p3.fits;

/* 높이 10px 짜리 좁은 띠에서도 박스 높이를 넘지 않는다 */
var b4 = { x:0, top:0, bottom:10, w:80, h:10 };
var p4 = photoPlanParagraph(ctx, longTxt, b4, mkItem('x', [{x:0,y:0,w:80,h:8}], 80, 8));
r.p4_h = p4.lines.length * p4.lineH; r.p4_hmax = 10; r.p4_size = p4.size;

/* ---- ⑦ 겹침 제거(de-overlap) ---- */
var A = { rect:{ x:10, y:10, w:100, h:30 } };
var B = { rect:{ x:10, y:30, w:100, h:30 } };
var C = { rect:{ x:60, y:15, w:80, h:12 } };
photoDeoverlapRects([A, B, C], 300, 200);
r.ov_ab = !!photoRectIntersect(A.rect, B.rect);
r.ov_ac = !!photoRectIntersect(A.rect, C.rect);
r.ov_bc = !!photoRectIntersect(B.rect, C.rect);
r.ov_area = A.rect.w * A.rect.h + B.rect.w * B.rect.h + C.rect.w * C.rect.h;
r.ov_each = [A.rect.w * A.rect.h, B.rect.w * B.rect.h, C.rect.w * C.rect.h];

/* photoPrepareRects: AI Vision 문단 box 가 겹쳐도 서로 안 겹치게 */
var aiItems = [
  { ai:true, text:'A', tr:'가', x:10, y:10, w:120, h:30, lines:[] },
  { ai:true, text:'B', tr:'나', x:10, y:34, w:120, h:30, lines:[] }
];
aiItems[0].lines = [{ x:10, y:10, w:120, h:30, text:'A' }];
aiItems[1].lines = [{ x:10, y:34, w:120, h:30, text:'B' }];
photoPrepareRects(aiItems, 300, 200);
r.ai_overlap = !!photoRectIntersect(aiItems[0].rect, aiItems[1].rect);
r.ai_r0 = aiItems[0].rect; r.ai_r1 = aiItems[1].rect;

/* ---- ⑦-2 photoPaintItem: 덮기 → 그리기, 박스 클립 안 ---- */
var paintCtx = mkCtx();
var psrc = mkSrc(200, 120, [230,215,195], [
  { x:14, y:16, w:40, h:14, rgb:[35,35,35] },
  { x:60, y:16, w:40, h:14, rgb:[35,35,35] }
]);
var pitem = {
  text:'Hello world', q:'Hello world', tr:'안녕 세상 사람들', failed:false,
  x:10, y:10, w:120, h:42,
  lines:[{ x:10, y:10, w:120, h:42 }],
  rect:{ x:10, y:10, w:120, h:42 }
};
var painted = photoPaintItem(paintCtx, psrc, pitem, [pitem], 200, 120);
r.paint_ok = painted;
r.paint_bg = pitem.bg; r.paint_ink = pitem.ink;
var idxSave = -1, idxClip = -1, idxFill = -1, idxText = -1, idxRestore = -1;
for(var k = 0; k < paintCtx.ops.length; k++){
  var op = paintCtx.ops[k][0];
  if(op === 'save' && idxSave < 0) idxSave = k;
  if(op === 'clip' && idxClip < 0) idxClip = k;
  if(op === 'fillRect' && idxFill < 0) idxFill = k;
  if(op === 'fillText' && idxText < 0) idxText = k;
  if(op === 'restore') idxRestore = k;
}
r.paint_order = [idxSave, idxClip, idxFill, idxText, idxRestore];
var fr = null, fts = [];
for(var k2 = 0; k2 < paintCtx.ops.length; k2++){
  if(paintCtx.ops[k2][0] === 'fillRect') fr = paintCtx.ops[k2];
  if(paintCtx.ops[k2][0] === 'fillText') fts.push(paintCtx.ops[k2]);
}
r.paint_rect = fr ? [fr[1], fr[2], fr[3], fr[4]] : null;
r.paint_rect_color = fr ? fr[5] : '';
r.paint_text_n = fts.length;
r.paint_text_inside = true; r.paint_text_color = fts.length ? fts[0][4] : '';
for(var k3 = 0; k3 < fts.length; k3++){
  if(fts[k3][1] < 10 || fts[k3][2] > 10 + 120 || fts[k3][3] < 10 || fts[k3][3] > 10 + 42) r.paint_text_inside = false;
}

/* 어두운 바탕에서는 흰 글씨 */
var paintCtx2 = mkCtx();
var psrc2 = mkSrc(200, 120, [18,22,30], [{ x:14, y:16, w:40, h:14, rgb:[240,240,240] }]);
var pitem2 = {
  text:'Dark hello', q:'Dark hello', tr:'어두운 배경 번역', failed:false, x:10, y:10, w:120, h:42,
  lines:[{ x:10, y:10, w:120, h:42 }], rect:{ x:10, y:10, w:120, h:42 }
};
r.paint2_ok = photoPaintItem(paintCtx2, psrc2, pitem2, [pitem2], 200, 120);
r.paint2_ink = pitem2.ink; r.paint2_bg = pitem2.bg;

/* 실패한 문단은 덮지 않는다 */
var pitem3 = { text:'fail', q:'fail', tr:'fail', failed:true, rect:{ x:0,y:0,w:50,h:20 } };
r.paint_fail = photoPaintItem(mkCtx(), psrc, pitem3, [pitem3], 200, 120);

/* 번역이 원문과 같으면 덮지 않는다 */
var pitem4 = { text:'same', q:'same', tr:'same', failed:false, rect:{ x:0,y:0,w:50,h:20 } };
r.paint_same = photoPaintItem(mkCtx(), psrc, pitem4, [pitem4], 200, 120);

JSON.stringify(r);
''',
])

ctx = quickjs.Context()
res = json.loads(ctx.eval(JS1))

print('\n[⑤ 실행 — 배경색 샘플링 · 밝기 대비 글자색]')
check('run_bg_light', res['bg_light_ok'], '%s (이상치 제외 → 종이색)' % res['bg_light'])
check('run_ink_light', res['ink_light'] == '#111111', '밝은 종이 → %s' % res['ink_light'])
check('run_bg_canvas_el', res['bg_el_ok'], '캔버스 요소를 넘겨도 종이색 %s' % res['bg_el'])
check('run_bg_dark', res['bg_dark_ok'], '%s (어두운 바탕)' % res['bg_dark'])
check('run_ink_dark', res['ink_dark'] == '#ffffff', '어두운 바탕 → %s' % res['ink_dark'])
check('run_ink_white', res['ink_white'] == '#111111', '흰 바탕 → %s' % res['ink_white'])
check('run_ink_black', res['ink_black'] == '#ffffff', '검은 바탕 → %s' % res['ink_black'])
check('run_ink_paper', res['ink_paper'] == '#111111', '종이색 → %s' % res['ink_paper'])
check('run_ink_navy', res['ink_navy'] == '#ffffff', '남색 바탕 → %s' % res['ink_navy'])
check('run_ink_hex', res['ink_hex'] == '#111111', '#hex 밝은 색 → %s' % res['ink_hex'])
check('run_ink_mid', res['ink_mid'] == '#111111' or res['ink_mid'] == '#ffffff',
      '중간 회색도 블랙/화이트 중 하나 → %s' % res['ink_mid'])

print('\n[⑥ 실행 — 폰트 자동 축소·줄바꿈·박스 안 맞춤]')
check('run_fit_short', res['p_fit'] is True and res['p_trunc1'] is False and res['p_size1'] >= 8,
      '짧은 번역 fits=%s size=%.1f' % (res['p_fit'], res['p_size1']))
check('run_fit_short_h', res['p_h1'] <= 24.5, '줄 높이 합 %.1f ≤ 24' % res['p_h1'])
check('run_p2_box', res['p2_h'] <= 24.5, '살짝 긴 번역 %.1f ≤ 24 (size=%.1f)' % (res['p2_h'], res['p2_size']))
check('run_p2_width', res['p2_wmax'] <= res['p2_tw'] + 1.01,
      '가장 긴 줄 %.1f ≤ 박스 폭 %.1f' % (res['p2_wmax'], res['p2_tw']))
check('run_long_min8', abs(res['p3_size'] - 8) < 0.01, '아주 긴 번역 → 최소 8px (%.1f)' % res['p3_size'])
check('run_long_box', res['p3_h'] <= res['p3_hmax'] + 0.5,
      '아주 긴 번역도 박스 높이 %.1f ≤ %d' % (res['p3_h'], res['p3_hmax']))
check('run_long_ellipsis', res['p3_trunc'] is True and res['p3_last'].endswith('…'),
      '8px 에서도 넘치면 마지막 줄 … (%s)' % res['p3_last'])
check('run_long_last_w', res['p3_last_w'] <= res['p3_tw'] + 0.6,
      '… 줄도 폭 안 %.1f ≤ %.1f' % (res['p3_last_w'], res['p3_tw']))
check('run_thin_band', res['p4_h'] <= res['p4_hmax'] + 0.5 and res['p4_size'] >= 4,
      '높이 10px 띠에서도 %.1f ≤ 10 (size=%.1f)' % (res['p4_h'], res['p4_size']))

print('\n[⑦ 실행 — 겹침 방지 · 박스 안만 덮기/그리기]')
check('run_deoverlap', (not res['ov_ab']) and (not res['ov_ac']) and (not res['ov_bc']),
      '겹치던 박스 3개 → 서로 안 겹침 (ab=%s ac=%s bc=%s)'
      % (res['ov_ab'], res['ov_ac'], res['ov_bc']))
check('run_deoverlap_area', res['ov_area'] > 0 and res['ov_area'] < 100*30 + 100*30 + 80*12,
      '겹친 띠만 잘라내고 나머지는 유지 (area=%s)' % res['ov_area'])
check('run_ai_prep_overlap', res['ai_overlap'] is False,
      'AI Vision 문단 box 겹침 제거: r0=%s r1=%s' % (res['ai_r0'], res['ai_r1']))
check('run_paint_ok', res['paint_ok'] is True, 'photoPaintItem 이 덮고 그렸다')
bg_p = re.match(r'rgb\((\d+),(\d+),(\d+)\)', res['paint_bg'] or '')
check('run_paint_bg', bool(bg_p) and abs(int(bg_p.group(1)) - 230) <= 8
      and abs(int(bg_p.group(2)) - 215) <= 8 and abs(int(bg_p.group(3)) - 195) <= 8,
      '배경색 %s (베이지 종이)' % res['paint_bg'])
check('run_paint_ink', res['paint_ink'] == '#111111' and res['paint_text_color'] == '#111111',
      '밝은 종이 → 글자 %s' % res['paint_text_color'])
order = res['paint_order']
check('run_paint_order', order[0] >= 0 and order[0] < order[1] < order[2] < order[3] < order[4],
      'save → clip → fillRect(덮기) → fillText → restore (%s)' % order)
check('run_paint_rect', res['paint_rect'] == [10, 10, 120, 42],
      '원문 자리(rect)를 그대로 덮는다 %s' % res['paint_rect'])
check('run_paint_text_inside', res['paint_text_inside'] is True and res['paint_text_n'] > 0,
      '번역 글자 %d줄 모두 박스 안' % res['paint_text_n'])
check('run_paint2_dark', res['paint2_ok'] is True and res['paint2_ink'] == '#ffffff',
      '어두운 바탕 → 흰 글씨 %s (%s)' % (res['paint2_ink'], res['paint2_bg']))
check('run_paint_skip', res['paint_fail'] is False and res['paint_same'] is False,
      '실패·동일 문단은 덮지 않음')

# ======================================================================
# ⑧ 실행 — 배치 번역 1회 호출 · 실패 시 개별 폴백
# ======================================================================
JS2_BASE = '\n'.join([
    HARNESS, CONSTS, '\n'.join(FUNCS),
    r"""
var __log = [];
var __sc = 'batch';
var __mode = { batch:'ok', ai:'ok', fb:'nomark', solo:'indiv' };
function translateQ(q, from, to){
  var sc = __sc, qq = String(q);
  __log.push({ sc: sc, q: qq });
  var mode = __mode[sc];
  if(mode === 'ok'){
    var s = qq.replace(/\s*\n+\s*/g, ' ');
    var out = s.replace(/\[\[(\d+)\]\]\s*[^\[]*/g, function(m, d){ return '[[' + d + ']] 번역' + d + ' '; });
    return Promise.resolve(out === s ? ('번역:' + s) : out);
  }
  if(mode === 'nomark') return Promise.resolve(qq.indexOf('[[') >= 0 ? '번호표가 사라진 번역' : ('개별:' + qq));
  if(mode === 'ok') return Promise.resolve('번역:' + qq);
  return Promise.resolve('개별:' + qq);
}
var items = [
  { text:'Chapter one', q:'Chapter one' },
  { text:'Fire safety', q:'Fire safety' },
  { text:'Structural walls', q:'Structural walls' },
  { text:'12345', q:'12345' },
  { text:'', q:'', tr:'' }
];
var each = 0, order = [], done = false;
function onEach(idx, item, doneCount, total){
  each++; order.push([idx, doneCount, total, item.tr]);
}
var aiItems2 = [
  { text:'Hello', q:'Hello', tr:'안녕', failed:false },
  { text:'World', q:'World' }
];
var fbItems = [
  { text:'One', q:'One' }, { text:'Two', q:'Two' }, { text:'Three', q:'Three' },
  { text:'Four', q:'Four' }, { text:'Five', q:'Five' }
];
var sItems = [{ text:'Solo', q:'Solo' }];

function collectR2(){
  var r2 = {};
  function callsOf(sc){ var o = []; for(var i = 0; i < __log.length; i++) if(__log[i].sc === sc) o.push(__log[i].q); return o; }
  var bc = callsOf('batch');
  r2.calls_batch = bc.length;
  r2.joined = bc.length ? bc[0] : '';
  r2.each = each; r2.order = order;
  r2.tr0 = items[0].tr; r2.tr2 = items[2].tr; r2.tr3 = items[3].tr; r2.tr4 = items[4].tr;
  r2.failed3 = !!items[3].failed;
  r2.has_letters_ok = photoHasLetters('Chapter');
  r2.done = done;
  var ac = callsOf('ai');
  r2.ai_calls = ac.length; r2.ai_joined = ac.length ? ac[0] : '';
  r2.ai_tr0 = aiItems2[0].tr; r2.ai_tr1 = aiItems2[1].tr;
  var fc = callsOf('fb');
  r2.fb_calls = fc.length; r2.fb_first = fc.length ? fc[0] : '';
  r2.fb_indiv = [];
  for(var i = 0; i < fc.length; i++) if(String(fc[i]).indexOf('[[') < 0) r2.fb_indiv.push(fc[i]);
  r2.fb_trs = [fbItems[0].tr, fbItems[1].tr, fbItems[2].tr, fbItems[3].tr, fbItems[4].tr];
  r2.fb_failed = [];
  for(var j = 0; j < fbItems.length; j++) r2.fb_failed.push(!!fbItems[j].failed);
  r2.parse_ok = JSON.stringify(photoBatchParse('[[1]] 하나 [[2]] 둘', 2));
  r2.parse_missing = photoBatchParse('[[1]] 하나', 2);
  r2.parse_none = photoBatchParse('그냥 번역', 2);
  r2.parse_space = JSON.stringify(photoBatchParse('[[ 1 ]] 하나 [[ 2 ]] 둘', 2));
  r2.pack = photoBatchPack(['가', '나']);
  var sc = callsOf('solo');
  r2.solo_calls = sc.length; r2.solo_tr = sItems[0].tr; r2.solo_q = sc.length ? sc[0] : '';
  return r2;
}
""",
])

SCENARIOS = [
    ("batch", "translatePhotoBlocks(items, 'en', 'ko', onEach).then(function(list){ done = (list === items); });"),
    ("ai", "translatePhotoBlocks(aiItems2, 'en', 'ko');"),
    ("fb", "translatePhotoBlocks(fbItems, 'en', 'ko');"),
    ("solo", "translatePhotoBlocks(sItems, 'en', 'ko');"),
]

ctx2 = quickjs.Context()
ctx2.eval(JS2_BASE)
for sc_name, sc_code in SCENARIOS:
    ctx2.eval("__sc = '%s';" % sc_name)
    ctx2.eval(sc_code)
    for _ in range(500):
        if not ctx2.execute_pending_job():
            break
res2 = json.loads(ctx2.eval('JSON.stringify(collectR2())'))

print('\n[⑧ 실행 — 배치 번역 1회 · 실패 시만 개별 폴백]')
check('run_batch_one_call', res2['calls_batch'] == 1,
      '문단 3개를 translateQ %d회로 (1회 배치)' % res2['calls_batch'])
check('run_batch_joined', '[[1]] Chapter one' in res2['joined'] and '[[3]] Structural walls' in res2['joined'],
      '번호표로 이어 붙여 보냄: %s' % (res2['joined'][:70] + '…'))
check('run_batch_tr', res2['tr0'] == '번역1' and res2['tr2'] == '번역3',
      '문단별 번역이 제자리에: %s / %s' % (res2['tr0'], res2['tr2']))
check('run_batch_skip', res2['tr3'] == '12345' and res2['failed3'] is False,
      '글자 없는 줄(숫자만)은 번역하지 않음')
check('run_batch_done', res2['done'] is True and res2['each'] == 5
      and [o[1] for o in res2['order']] == [1, 2, 3, 4, 5],
      'onEach 5회(번역 3 + 숫자 1 + 빈 줄 1) · 완료 보고 1..5')
check('run_batch_ai_skip', res2['ai_calls'] == 1 and res2['ai_joined'] == 'World'
      and res2['ai_tr0'] == '안녕' and res2['ai_tr1'] == '번역:World',
      'AI 사전 번역 문단은 빼고 나머지만 요청: %s → %s' % (res2['ai_joined'][:40], res2['ai_tr1']))
check('run_fallback', res2['fb_calls'] == 6 and len(res2['fb_indiv']) == 5,
      '번호표 깨짐 → 배치 1 + 개별 5 = %d회' % res2['fb_calls'])
check('run_fallback_trs', res2['fb_trs'] == ['개별:One', '개별:Two', '개별:Three', '개별:Four', '개별:Five'],
      '개별 폴백 번역이 모두 제자리에')
check('run_fallback_not_failed', res2['fb_failed'] == [False, False, False, False, False],
      '폴백 성공 시 failed=false')
check('run_parse_ok', res2['parse_ok'] == '["하나","둘"]', '번호표 파싱 %s' % res2['parse_ok'])
check('run_parse_space', res2['parse_space'] == '["하나","둘"]', '공백 낀 번호표도 파싱')
check('run_parse_missing', res2['parse_missing'] is None and res2['parse_none'] is None,
      '빠지거나 없는 번호표 → null(폴백)')
check('run_pack', res2['pack'] == '[[1]] 가\n[[2]] 나', 'photoBatchPack 형식')
check('run_solo', res2['solo_calls'] == 1 and res2['solo_q'] == 'Solo' and res2['solo_tr'] == '개별:Solo',
      '문단 1개면 번호표 없이 그대로 1회')

# ======================================================================
# ⑧-2 실행 — AI Vision 박스 비율(0~1) 판별: 1을 조금 넘는 비율 박스도 픽셀로 오해하지 않는다
# ======================================================================
AIB = func_src(html, 'aiPhotoBlocks')
B64F = func_src(html, 'b64FromDataUrl')

JS3 = '\n'.join([
    HARNESS,
    r"""
function langDisplayName(c){ return c === 'ko' ? 'Korean' : 'English'; }
var __aiReply = '';
function callAiProvider(prompt, img){ return Promise.resolve(__aiReply); }
""",
    AIB, B64F,
    r"""
var r3 = {};
__aiReply = JSON.stringify({ blocks: [
  { text: 'Point', tr: '요점', box: [0.6908, 0.0934, 0.8524, 0.1197] },
  { text: 'Title', tr: '제목', box: [0.0515, 0.0674, 0.7381, 0.0768] }
] });
var out1 = null;
aiPhotoBlocks('data:image/jpeg;base64,AAAA', 400, 600, 'en', 'ko').then(function(r){ out1 = r; }, function(e){ out1 = { err: String(e && e.message) }; });
r3.frac_out = out1;
""",
])
ctx3 = quickjs.Context()
ctx3.eval(JS3)
for _ in range(200):
    if not ctx3.execute_pending_job():
        break
# 다시 꺼내기 (then 이 끝난 뒤 out1)
res3 = json.loads(ctx3.eval("JSON.stringify({ out1: out1 })"))
o1 = res3['out1']
blk1 = (o1 or {}).get('blocks', [{}])[0] if o1 and not o1.get('err') else {}

JS3b = '\n'.join([
    HARNESS,
    r"""
function langDisplayName(c){ return c === 'ko' ? 'Korean' : 'English'; }
var __aiReply = '';
function callAiProvider(prompt, img){ return Promise.resolve(__aiReply); }
""",
    AIB, B64F,
    r"""
var r3b = {};
__aiReply = JSON.stringify({ blocks: [
  { text: 'Point', tr: '요점', box: [100, 200, 120, 30] }
] });
var out2 = null;
aiPhotoBlocks('data:image/jpeg;base64,AAAA', 400, 600, 'en', 'ko').then(function(r){ out2 = r; }, function(e){ out2 = { err: String(e && e.message) }; });
""",
])
ctx3b = quickjs.Context()
ctx3b.eval(JS3b)
for _ in range(200):
    if not ctx3b.execute_pending_job():
        break
res3b = json.loads(ctx3b.eval("JSON.stringify({ out2: out2 })"))
o2 = res3b['out2']
blk2 = (o2 or {}).get('blocks', [{}])[0] if o2 and not o2.get('err') else {}

# 정상 순서 [x,y,w,h] 박스는 그대로 (축 바꿈 안 함)
JS3c = '\n'.join([
    HARNESS,
    r"""
function langDisplayName(c){ return c === 'ko' ? 'Korean' : 'English'; }
var __aiReply = '';
function callAiProvider(prompt, img){ return Promise.resolve(__aiReply); }
""",
    AIB, B64F,
    r"""
__aiReply = JSON.stringify({ blocks: [
  { text: 'Hello', tr: '안녕', box: [0.1, 0.2, 0.3, 0.1] },
  { text: 'World', tr: '세계', box: [0.5, 0.6, 0.2, 0.1] }
] });
var out3 = null;
aiPhotoBlocks('data:image/jpeg;base64,AAAA', 400, 600, 'en', 'ko').then(function(r){ out3 = r; }, function(e){ out3 = { err: String(e && e.message) }; });
""",
])
ctx3c = quickjs.Context()
ctx3c.eval(JS3c)
for _ in range(200):
    if not ctx3c.execute_pending_job():
        break
o3 = json.loads(ctx3c.eval("JSON.stringify({ out3: out3 })"))['out3']
b3 = (o3 or {}).get('blocks', [{}])[0] if o3 and not o3.get('err') else {}

print('\n[⑧-2 실행 — AI Vision 박스 비율·순서 판별]')
check('static_ai_frac_thresh', 'Math.abs(+qb[qk] || 0) > 2' in AIREAD,
      '비율/픽셀 판별 기준 1.5 → 2 (1을 조금 넘는 비율 박스 허용)')
check('static_ai_swap', 'badYX === 0 && badXY > 0' in AIREAD and 'swapXY' in AIREAD,
      '모델이 [y,x,w,h] 로 준 박스는 축을 바꿔 읽는다 (애매하면 안 바꿈)')
check('run_ai_frac_scaled', bool(blk1) and abs(blk1.get('x', -1) - 0.0934 * 400) < 1.0
      and abs(blk1.get('y', -1) - 0.6908 * 600) < 1.0
      and abs(blk1.get('h', -1) - 0.1197 * 600) < 1.0,
      '[y,x] 순서 비율 박스 → 축 바꿔 픽셀 변환 x=%s y=%s h=%s' % (blk1.get('x'), blk1.get('y'), blk1.get('h')))
check('run_ai_frac_clamp', bool(blk1) and blk1.get('x', 0) + blk1.get('w', 0) <= 400.01,
      '넘친 폭은 이미지 안으로 자른다 x+w=%s' % ((blk1.get('x') or 0) + (blk1.get('w') or 0)))
check('run_ai_pixel_kept', bool(blk2) and blk2.get('x') == 100 and blk2.get('y') == 200
      and blk2.get('w') == 120 and blk2.get('h') == 30,
      '진짜 픽셀 박스는 그대로 %s' % blk2)
check('run_ai_normal_order', bool(b3) and abs(b3.get('x', -1) - 40) < 0.01
      and abs(b3.get('y', -1) - 120) < 0.01 and abs(b3.get('w', -1) - 120) < 0.01,
      '정상 [x,y] 박스는 축 안 바꿈 x=%s y=%s' % (b3.get('x'), b3.get('y')))

# ======================================================================
# ⑨ 버전 · 파일 · 문법
# ======================================================================
print('\n[⑨ 버전 · 동기화 · 문법]')
check('ver_code', 'versionCode = 184' in gradle, 'versionCode 170')
check('ver_name', 'versionName = "1.8.4"' in gradle, 'versionName 1.7.0')
check('ver_footer', 'June bee Version 1.8.4' in html and 'June bee Version 1.6.9' not in html,
      '하단 June bee Version 1.8.4')
check('notice_v170', 'June bee v170 업데이트' in html, '업데이트 안내 v170')
check('same_asset', os.path.exists(ASSETS) and open(ASSETS, 'rb').read() == open(path, 'rb').read(),
      'index.html == assets/index.html')
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.S)
bad = 0
for b in scripts:
    try:
        esprima.parseScript(b)
    except Exception as e:
        bad += 1
        print('   문법 오류:', str(e)[:120])
check('js_syntax', bad == 0, '스크립트 %d개 문법 정상' % len(scripts))

print('\n%d개 검사 · 실패 %d개' % (checks[0], len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
    sys.exit(1)
