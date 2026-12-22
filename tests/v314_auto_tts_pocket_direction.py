# -*- coding: utf-8 -*-
"""v314 검사 — SKIP (v316 기준선 복원으로 modules/v314-voice.js 삭제됨)

v316 에서 v283 음성·이어폰(SCO)·TTS 오디오 코어 기준선으로 되돌리며 v314-voice.js · v315-stt.js 가
제거됐다. 이 테스트는 삭제된 모듈을 읽으므로 안내만 남기고 건너뛴다.
v318 이후의 자동모드/핸즈프리 동작은 tests/v318_stereo_tier.py 에서 검사한다.
"""
import sys

print('SKIP v314_auto_tts_pocket_direction.py — modules/v314-voice.js removed in v316 baseline (see tests/v318_stereo_tier.py)')
print('ALL_PASS')
sys.exit(0)
