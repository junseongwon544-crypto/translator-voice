# -*- coding: utf-8 -*-
"""v115 검사 — 음성 읽기 기호 제거(plainForSpeech)와 JPEG EXIF GPS 파서.

index.html 안의 두 블록을 그대로 떼어 QuickJS 로 실행한다.
  1) plainForDisplay / plainForSpeech / aiExtractMapTag
  2) jpegExifGps / exifGpsLatLon

  python3 tests/speech_v115.py [index.html 경로]
"""
import json
import os
import re
import struct
import sys

import quickjs

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, os.pardir, 'index.html')
path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
html = open(path, encoding='utf-8').read()
try:
    import v290_testlib as _v290tl
    html = _v290tl.inline_modules(html)
except Exception:
    pass


def grab(tag):
    start = html.index('/* ==== v115 ' + tag)
    end = html.index('/* ==== /v115 ' + tag)
    end = html.index('*/', end) + 2
    return html[start:end]


speech_block = grab('speech-clean helpers')
exif_block = grab('exif-gps helpers')


# ---------------------------------------------------------------- EXIF 샘플
def _rational(num, den):
    return struct.pack('<II', num, den)


def _deg_to_dms(value):
    value = abs(value)
    deg = int(value)
    rest = (value - deg) * 60
    minute = int(rest)
    sec = (rest - minute) * 60
    return [_rational(deg, 1), _rational(minute, 1), _rational(int(round(sec * 10000)), 10000)]


def build_exif_jpeg(lat, lon, lat_ref='N', lon_ref='E'):
    """GPS 태그가 들어 있는 최소 JPEG(APP1/EXIF) 를 만든다."""
    gps_ifd_off = 8 + 18           # TIFF 헤더(8) + IFD0(2 + 12 + 4)
    data_off = gps_ifd_off + 54    # GPS IFD(2 + 4*12 + 4) 뒤에 rational 값이 온다
    lat_off = data_off
    lon_off = lat_off + 24

    tiff = bytearray()
    tiff += b'II' + struct.pack('<H', 42) + struct.pack('<I', 8)          # 헤더
    tiff += struct.pack('<H', 1)                                          # IFD0: 엔트리 1개
    tiff += struct.pack('<HHI', 0x8825, 4, 1) + struct.pack('<I', gps_ifd_off)   # GPS IFD 포인터
    tiff += struct.pack('<I', 0)                                          # 다음 IFD 없음
    assert len(tiff) == gps_ifd_off

    tiff += struct.pack('<H', 4)                                          # GPS IFD: 엔트리 4개
    tiff += struct.pack('<HHI', 0x0001, 2, 2) + lat_ref.encode() + b'\x00' * (4 - len(lat_ref))
    tiff += struct.pack('<HHI', 0x0002, 5, 3) + struct.pack('<I', lat_off)
    tiff += struct.pack('<HHI', 0x0003, 2, 2) + lon_ref.encode() + b'\x00' * (4 - len(lon_ref))
    tiff += struct.pack('<HHI', 0x0004, 5, 3) + struct.pack('<I', lon_off)
    tiff += struct.pack('<I', 0)
    assert len(tiff) == data_off

    for r in _deg_to_dms(lat) + _deg_to_dms(lon):
        tiff += r
    assert len(tiff) == lon_off + 24

    payload = b'Exif\x00\x00' + bytes(tiff)
    app1 = b'\xff\xe1' + struct.pack('>H', len(payload) + 2) + payload
    return b'\xff\xd8' + app1 + b'\xff\xd9'


def build_plain_jpeg():
    """GPS 가 없는 JPEG (APP0 만 있고 바로 EOI)."""
    app0 = b'\xff\xe0' + struct.pack('>H', 16) + b'JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00'
    return b'\xff\xd8' + app0 + b'\xff\xd9'


LAT, LON = 35.8714, 129.0915
exif_jpeg = build_exif_jpeg(LAT, LON)
plain_jpeg = build_plain_jpeg()

HARNESS = r'''
var EXIF = new Uint8Array(JSON.parse(__EXIF_JSON__));
var PLAIN = new Uint8Array(JSON.parse(__PLAIN_JSON__));
var r = {};
function t(name, got){ r[name] = got; }

t('bold', plainForSpeech('**굵게**'));
t('bold_line', plainForSpeech('**굵게** 문장입니다'));
t('heading', plainForSpeech('# 제목'));
t('heading2', plainForSpeech('## 오늘의 메뉴'));
t('bullet', plainForSpeech('- 목록'));
t('bullet2', plainForSpeech('• 목록 둘째'));
t('link', plainForSpeech('[링크](http://x)'));
t('image', plainForSpeech('![사진](http://x/a.jpg) 사진 설명'));
t('emoji', plainForSpeech('이모지 😀 확인'));
t('codeblock', plainForSpeech('```js\nvar a = 1;\n```\n본문입니다'));
t('inline_code', plainForSpeech('`코드` 값'));
t('numbers', plainForSpeech('가격은 3,000원이고 10% 할인'));
t('quote', plainForSpeech('> 인용한 말'));
var mt = aiExtractMapTag('경복궁은 조선의 법궁입니다.\n둘러볼 만한 곳도 많아요.\n[MAP: 서울 종로구 경복궁]');
t('map_text', mt.text);
t('map_query', mt.query);
t('map_speech', plainForSpeech('경복궁 설명입니다. [MAP: 서울 종로구 경복궁]'));
var g = exifGpsLatLon(EXIF);
t('exif', g ? [g.lat, g.lon] : null);
t('exif_none', exifGpsLatLon(PLAIN));
JSON.stringify(r);
'''

js = (speech_block + '\n' + exif_block + '\n' + HARNESS)
js = js.replace('__EXIF_JSON__', repr(json.dumps(list(exif_jpeg))))
js = js.replace('__PLAIN_JSON__', repr(json.dumps(list(plain_jpeg))))

ctx = quickjs.Context()
raw = ctx.eval(js)
got = json.loads(raw)

fails = []
checks = [0]


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-12s %s' % (name, detail))
    else:
        fails.append(name)
        print('  FAIL %-12s %s' % (name, detail))


print('speech / map / exif 검사 —', path)
check('bold', got.get('bold') == '굵게', repr(got.get('bold')))
check('bold_line', got.get('bold_line') == '굵게 문장입니다', repr(got.get('bold_line')))
check('heading', got.get('heading') == '제목', repr(got.get('heading')))
check('heading2', got.get('heading2') == '오늘의 메뉴', repr(got.get('heading2')))
check('bullet', got.get('bullet') == '목록', repr(got.get('bullet')))
check('bullet2', got.get('bullet2') == '목록 둘째', repr(got.get('bullet2')))
check('link', got.get('link') == '링크', repr(got.get('link')))
check('image', got.get('image') == '사진 설명', repr(got.get('image')))
check('emoji', got.get('emoji') == '이모지 확인', repr(got.get('emoji')))
check('codeblock', got.get('codeblock') == '본문입니다', repr(got.get('codeblock')))
check('inline_code', got.get('inline_code') == '코드 값', repr(got.get('inline_code')))
check('numbers', got.get('numbers') == '가격은 3,000원이고 10% 할인', repr(got.get('numbers')))
check('quote', got.get('quote') == '인용한 말', repr(got.get('quote')))

mt = got.get('map_text') or ''
check('map_text', 'MAP' not in mt and '경복궁은 조선의 법궁입니다.' in mt, repr(mt))
check('map_query', got.get('map_query') == '서울 종로구 경복궁', repr(got.get('map_query')))
check('map_speech', '[MAP' not in (got.get('map_speech') or '') and '경복궁 설명입니다.' in (got.get('map_speech') or ''),
      repr(got.get('map_speech')))

gps = got.get('exif')
check('exif', bool(gps) and abs(gps[0] - LAT) < 1e-4 and abs(gps[1] - LON) < 1e-4, repr(gps))
check('exif_none', got.get('exif_none') is None, repr(got.get('exif_none')))

if fails:
    print('실패:', ', '.join(fails))
    sys.exit(1)
print('모두 통과 (%d개)' % checks[0])
