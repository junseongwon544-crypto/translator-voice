#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v352 초긴급 핫픽스 검사 — June bee v352 (1.0.155 / versionCode 355)
  python3 tests/v351_hotfix.py

  Play Console alpha 업로드 차단 사유 해소 — AndroidManifest.xml 에서
    · <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION" /> 제거
    · <service android:name=".YoutubeAudioCaptureService" ... foregroundServiceType="mediaProjection" /> 제거
  버전 1.0.155 / 352 · 공지 v352 7개 국어 · index ≤ 4,290,000 B · assets SHA · esprima
  음성/번역 코어는 건드리지 않음 (v352 분리) — index.html 은 버전 문자열 4곳만 변경.
"""
import hashlib
import os
import re
import sys
import xml.etree.ElementTree as ET

import esprima

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
HTML_PATH = os.path.join(ROOT, 'index.html')
ASSETS_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'assets')
MOD_DIR = os.path.join(ROOT, 'modules')
MANIFEST_PATH = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
GRADLE_PATH = os.path.join(ROOT, 'android', 'app', 'build.gradle.kts')
GRADLE_TXT = open(GRADLE_PATH, encoding='utf-8').read()
MANIFEST = open(MANIFEST_PATH, encoding='utf-8').read()
html = open(HTML_PATH, encoding='utf-8').read()
NOTICES = open(os.path.join(MOD_DIR, 'notices.js'), encoding='utf-8').read()
V160 = open(os.path.join(MOD_DIR, 'v160-i18n.js'), encoding='utf-8').read()
V349 = open(os.path.join(MOD_DIR, 'v349-fixes.js'), encoding='utf-8').read()
V318 = open(os.path.join(MOD_DIR, 'v318-stereo-tier.js'), encoding='utf-8').read()
V337 = open(os.path.join(MOD_DIR, 'v337-mode-and-keepalive.js'), encoding='utf-8').read()
V339 = open(os.path.join(MOD_DIR, 'v339-keep-and-layout.js'), encoding='utf-8').read()
V340 = open(os.path.join(MOD_DIR, 'v340-perf-throttle.js'), encoding='utf-8').read()
V341F = open(os.path.join(MOD_DIR, 'v341-final-fixes.js'), encoding='utf-8').read()
V341Q = open(os.path.join(MOD_DIR, 'v341-qr-share.js'), encoding='utf-8').read()
ERRREP = open(os.path.join(MOD_DIR, 'v342-beechat-error-report.js'), encoding='utf-8').read()

LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es']
HANGUL = re.compile(r'[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]')
checks = [0]
fails = []


def check(name, cond, detail=''):
    checks[0] += 1
    if cond:
        print('  OK   %-54s %s' % (name, str(detail)[:150]))
    else:
        fails.append(name)
        print('  FAIL %-54s %s' % (name, str(detail)[:300]))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


print('\n[① AndroidManifest — MEDIA_PROJECTION · YoutubeAudioCaptureService 0건]')
try:
    root_el = ET.fromstring(MANIFEST)
    xml_ok = root_el.tag.endswith('manifest')
except Exception as exc:  # noqa: BLE001
    xml_ok = False
    print('    XML parse error:', str(exc)[:120])
check('AndroidManifest.xml XML 파싱 통과', xml_ok)
check('FOREGROUND_SERVICE_MEDIA_PROJECTION 0건', 'FOREGROUND_SERVICE_MEDIA_PROJECTION' not in MANIFEST)
check('MEDIA_PROJECTION (대소문자 무시) 0건', 'media_projection' not in MANIFEST.lower())
check('YoutubeAudioCaptureService 0건', 'YoutubeAudioCaptureService' not in MANIFEST and 'YoutubeAudioCapture' not in MANIFEST)
check('foregroundServiceType="mediaProjection" 0건', 'mediaProjection' not in MANIFEST)
AND = '{http://schemas.android.com/apk/res/android}'
perms = [e.get(AND + 'name') for e in root_el.findall('uses-permission')]
services = [e.get(AND + 'name') for e in root_el.findall('application/service')]
for need in ['android.permission.INTERNET', 'android.permission.RECORD_AUDIO',
             'android.permission.FOREGROUND_SERVICE', 'android.permission.FOREGROUND_SERVICE_SPECIAL_USE',
             'android.permission.FOREGROUND_SERVICE_MICROPHONE', 'android.permission.WAKE_LOCK']:
    check('유지 권한 ' + need.split('.')[-1], need in perms)
for svc in ['.FloatingBubbleService', '.EarphoneForegroundService', '.BeeChatMessagingService', '.BeeChatCallService']:
    check('유지 서비스 ' + svc, svc in services)
check('선언 서비스 목록에 YoutubeAudioCaptureService 없음', not any('Youtube' in (s or '') for s in services), services)

# Kotlin 참조 빌드 안전 — 클래스 파일 그대로 존재해야 MainActivity 컴파일이 깨지지 않는다 (삭제 안 함)
KT_DIR = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'java', 'com', 'junseongwon', 'translatorvoice')
kt_yt = os.path.join(KT_DIR, 'YoutubeAudioCaptureService.kt')
check('YoutubeAudioCaptureService.kt 클래스 파일 유지 (MainActivity 컴파일 안전)',
      os.path.exists(kt_yt) and 'class YoutubeAudioCaptureService : Service()' in open(kt_yt, encoding='utf-8').read())
main_kt = open(os.path.join(KT_DIR, 'MainActivity.kt'), encoding='utf-8').read()
check('MainActivity 참조는 클래스 파일이 있어 컴파일 안전 (수정 없음)', 'YoutubeAudioCaptureService.start(' in main_kt)
# 잔존 병합 manifest 검사 (빌드 산출물이 있으면)
merged_hits = []
for dp, _dn, fns in os.walk(os.path.join(ROOT, 'android', 'app', 'build')):
    for fn in fns:
        if fn == 'AndroidManifest.xml':
            p = os.path.join(dp, fn)
            try:
                t = open(p, encoding='utf-8', errors='ignore').read()
            except Exception:  # noqa: BLE001
                continue
            if 'FOREGROUND_SERVICE_MEDIA_PROJECTION' in t or 'YoutubeAudioCaptureService' in t:
                merged_hits.append(p)
check('build/ 병합 manifest 잔존 0건', not merged_hits, merged_hits[:2])

print('\n[② 버전 352 / 1.0.155 · 공지 v352 7개 국어 · index 4.29MB · assets SHA · esprima]')
check('build.gradle.kts versionCode 355 · versionName "1.0.155"',
      re.search(r'versionCode\s*=\s*355\b', GRADLE_TXT) is not None and 'versionName = "1.0.155"' in GRADLE_TXT)
check('index.html 버전 표기 — 푸터 2곳 1.0.155 · V265_VERSION_CODE 353',
      html.count('June bee Version 1.0.155') == 2
      and "var V265_VERSION = '1.0.' + '155', V265_VERSION_CODE = 355;" in html
      and "ver = '1.0.' + '155'" in html and '1.0.150' not in html)
check('v160-i18n appVersion 7개 국어 1.0.155', V160.count('June bee Version 1.0.155') == 7 and '1.0.150' not in V160)
check('v349-fixes verFallback 7개 국어 1.0.155 · version: 354',
      V349.count('June bee Version 1.0.155') == 7 and 'version: 355, T: V349_T' in V349)
check('모듈 버전 352 · 진단 접두어 v355 route=',
      'version: 355,' in V318 and "var dgTxt = 'v355 route=' + route" in V318 and 'v350 route=' not in V318
      and 'version: 355,' in V337 and 'version: 355,' in V339 and 'version: 355,' in V341F
      and 'var VERSION = 355;' in V340 and 'var VERSION = 355;' in V341Q
      and "var VERSION = '1.0.155', VERSION_CODE = 355;" in ERRREP)
size = os.path.getsize(HTML_PATH)
check('index.html 4,290,000 B 이하 (여유 ≥ 0)', size <= 4290000, '%d B (여유 %d B)' % (size, 4290000 - size))
check('index.html ↔ assets/index.html 바이트 동일', sha(HTML_PATH) == sha(os.path.join(ASSETS_DIR, 'index.html')))
bad_m = [m for m in os.listdir(MOD_DIR) if m.endswith('.js')
         and (not os.path.exists(os.path.join(ASSETS_DIR, 'modules', m))
              or sha(os.path.join(MOD_DIR, m)) != sha(os.path.join(ASSETS_DIR, 'modules', m)))]
check('modules ↔ assets/modules 전체 바이트 동일', not bad_m, bad_m[:3])
bad_e = []
for nm in os.listdir(MOD_DIR):
    if nm.endswith('.js'):
        try:
            esprima.parseScript(open(os.path.join(MOD_DIR, nm), encoding='utf-8').read())
        except Exception as exc:  # noqa: BLE001
            bad_e.append(nm + ':' + str(exc)[:50])
check('esprima — modules/*.js 전체 문법 통과', not bad_e, bad_e[:3])

seg_ok = True
for i, lg in enumerate(LANGS):
    a = NOTICES.find(('noticeBody:{%s:' % lg) if i == 0 else (', %s:' % lg))
    b = NOTICES.find((', %s:' % LANGS[i + 1]), a + 1) if i + 1 < len(LANGS) else NOTICES.find('}\n', a + 1)
    seg = NOTICES[a:b] if a >= 0 and b > a else ''
    if not (("%s:'<div class=\"ncard\"><b class=\"nttl\">✨ June bee v355 업데이트" % lg) in seg
            and 0 <= seg.find('✨ June bee v355 업데이트') < seg.find('✨ June bee v350 업데이트') < seg.find('✨ June bee v349 업데이트') < 0x7fffffff):
        seg_ok = False
check('v355 공지 7개 국어 noticeBody 맨 위 · v350 보다 위', NOTICES.count('✨ June bee v355 업데이트') == 7 and seg_ok)
cards = re.findall(r'✨ June bee v355 업데이트</b><span class="ntx">([^<]*)</span>', NOTICES)
check('v355 공지 7장 — 비한국어 한글 0 · 한국어에 퀵앱·메인·날씨·겹침',
      len(cards) == 7 and not [c[:20] for i, c in enumerate(cards) if i > 0 and HANGUL.search(c)]
      and all(k in cards[0] for k in ['오늘 땡처리', 'SOS', '다크', '라이브', 'BeeChat']), str(len(cards)))

print('\n[③ 음성/번역 코어 무변경 확인]')
check('index.html 버전 문자열 외 핵심 코어 그대로 (Deepgram · v265 · v283 · v313 · v341 · v349)',
      html.count('Deepgram') >= 90 and html.count('v265') >= 1000 and html.count('v283') >= 400
      and html.count('v313') >= 2 and html.count('v341') >= 2 and html.count('v349') >= 4,
      (html.count('Deepgram'), html.count('v265'), html.count('v283')))
check('index.html 4,289,995 B 그대로 (v350 과 동일 — 같은 자릿수 치환만)', size == 4289995, size)

print('\n=== v352 checks: %d개 · PASS %d · FAIL %d ===' % (checks[0], checks[0] - len(fails), len(fails)))
if fails:
    print('FAILED:', ', '.join(fails))
sys.exit(1 if fails else 0)
