package com.junseongwon.translatorvoice

import kotlin.math.max
import kotlin.math.min
import kotlin.math.sqrt

/**
 * v278 🇰🇷 말 끝 억양(피치) 감지 — 경량 자기상관(autocorrelation) 추정.
 *
 * · 발화 끝 유성음 구간(마지막 ~0.35초)의 피치와 그 앞 구간(~0.35초)의 피치를 비교한다
 * · 끝 피치가 12% 이상 오르면 "rising" · 11% 이상 내려가면 "falling" · 그 밖은 "flat"
 * · 기준값·알고리즘은 index.html 의 v278PitchAnalyze 와 같다 (같은 값·같은 임계값)
 * · WhisperSpeech(AudioRecord 16kHz PCM) · DeepgramSpeech(최근 PCM 링버퍼) 둘 다 부른다
 * · MainActivity 가 srPitch{dir} 이벤트로 페이지에 넘기고, 페이지는 srFinal 직후
 *   v278FinalizeSpeech(text, lang, dir) 로 상승 억양이면 '?' 를 붙인다
 */
object PitchTail {
    const val TAIL_MS = 350        // 발화 끝 유성음 구간 (~0.35초)
    const val PREV_MS = 350        // 앞 구간 (~0.35초)
    const val RISE = 1.12          // 12% 이상 상승 → rising
    const val FALL = 0.89          // 11% 이상 하강 → falling
    const val F_MIN = 70.0         // Hz
    const val F_MAX = 450.0        // Hz
    const val WIN_MS = 40          // 피치 한 점을 잴 창 (40ms)
    const val RMS_MIN = 0.008      // 이보다 작으면 무음 (float -1..1 기준)
    const val CORR_MIN = 0.35      // 자기상관 피크 최소값 (유성음 판정)
    const val PEAK_RATIO = 0.85    // 기본 주기 봉우리로 볼 최소 비율 (옥타브 오류 방지)

    /**
     * seg(float -1..1) 한 창의 피치(Hz) — 자기상관이 가장 큰 지연(lag) → sr/lag.
     * 가장 큰 상관이 아니라 '가장 짧은 지연(기본 주기)'의 국소 봉우리를 고른다 (배음·옥타브 오류 방지).
     * 무음·비주기음이면 0.0
     */
    fun pitchHz(seg: FloatArray, from: Int, len: Int, sampleRate: Int): Double {
        if (len < 8) return 0.0
        val sr = if (sampleRate > 0) sampleRate else 16000
        val minLag = max(1, (sr / F_MAX).toInt())
        val maxLag = min(len - 2, (sr / F_MIN).toInt())
        if (maxLag <= minLag) return 0.0
        var sum = 0.0
        for (i in 0 until len) sum += seg[from + i]
        val mean = sum / len
        val x = DoubleArray(len)
        var energy = 0.0
        for (i in 0 until len) {
            val v = seg[from + i] - mean
            x[i] = v
            energy += v * v
        }
        if (energy / len < RMS_MIN * RMS_MIN) return 0.0
        val n = maxLag - minLag + 1
        val corr = DoubleArray(n)
        var best = 0.0
        var bestLag = 0
        var idx = 0
        for (lag in minLag..maxLag) {
            var s = 0.0
            val cnt = len - lag
            for (i in 0 until cnt) s += x[i] * x[i + lag]
            s /= cnt
            corr[idx++] = s
            if (s > best) {
                best = s
                bestLag = lag
            }
        }
        if (bestLag <= 0 || best < (energy / len) * CORR_MIN) return 0.0
        var chosen = bestLag
        for (i in 1 until corr.size - 1) {
            if (corr[i] >= best * PEAK_RATIO && corr[i] >= corr[i - 1] && corr[i] >= corr[i + 1]) {
                chosen = minLag + i
                break
            }
        }
        return sr.toDouble() / chosen
    }

    /** 구간(float 배열) 전체에 고르게 4개 창을 재어 가운데값(중앙값) 피치를 돌려준다 */
    fun segmentPitch(seg: FloatArray, sr: Int): Double {
        val win = sr * WIN_MS / 1000
        if (seg.size < win || win < 8) return 0.0
        val maxStart = seg.size - win
        val found = ArrayList<Double>(4)
        for (i in 0 until 4) {
            val st = if (i == 0) 0 else maxStart * i / 3
            val p = pitchHz(seg, st, win, sr)
            if (p > 0.0) found.add(p)
        }
        if (found.isEmpty()) return 0.0
        found.sort()
        return found[found.size / 2]
    }

    /** pcm 의 끝에서부터 20ms 창의 소리를 보아 마지막 유성음이 끝나는 자리(샘플 인덱스) */
    private fun voicedEnd(pcm: FloatArray, sr: Int): Int {
        val w = max(1, sr / 50)
        var s = pcm.size - w
        while (s >= 0) {
            var e = 0.0
            for (j in s until s + w) e += pcm[j] * pcm[j]
            if (sqrt(e / w) >= RMS_MIN) return s + w
            s -= w
        }
        return pcm.size
    }

    /** PCM(float -1..1)에서 말 끝 억양 방향 — "rising" / "falling" / "flat" */
    fun directionFloat(pcm: FloatArray, sampleRate: Int): String {
        val sr = if (sampleRate > 0) sampleRate else 16000
        if (pcm.size < sr / 5) return "flat"
        val end = voicedEnd(pcm, sr)
        val tailN = sr * TAIL_MS / 1000
        val prevN = sr * PREV_MS / 1000
        val tailStart = max(0, end - tailN)
        val prevEnd = tailStart
        val prevStart = max(0, prevEnd - prevN)
        if (end - tailStart < tailN / 2 || prevEnd - prevStart < prevN / 2) return "flat"
        val tail = pcm.copyOfRange(tailStart, end)
        val prev = pcm.copyOfRange(prevStart, prevEnd)
        val tp = segmentPitch(tail, sr)
        val pp = segmentPitch(prev, sr)
        if (tp <= 0.0 || pp <= 0.0) return "flat"
        val ratio = tp / pp
        return when {
            ratio >= RISE -> "rising"
            ratio <= FALL -> "falling"
            else -> "flat"
        }
    }

    /** ShortArray(정수 PCM) → FloatArray(-1..1) */
    fun toFloats(pcm: ShortArray, from: Int = 0, to: Int = pcm.size): FloatArray {
        val a = max(0, from)
        val b = min(pcm.size, to)
        val out = FloatArray(max(0, b - a))
        for (i in out.indices) out[i] = pcm[a + i] / 32768.0f
        return out
    }

    /** 최근 PCM 프레임들(ShortArray, 앞→뒤 순서) 중 마지막 ~0.8초만 이어 붙여 방향을 잰다 (DeepgramSpeech) */
    fun directionFrames(frames: Collection<ShortArray>, sampleRate: Int): String {
        val sr = if (sampleRate > 0) sampleRate else 16000
        if (frames.isEmpty()) return "flat"
        val list = frames.toList()
        val want = sr * (TAIL_MS + PREV_MS + 100) / 1000
        var total = 0
        var start = list.size
        while (start > 0 && total + list[start - 1].size <= want) {
            start--
            total += list[start].size
        }
        if (start == list.size) {
            start = list.size - 1
            total = list[start].size
        }
        val buf = ShortArray(total)
        var p = 0
        for (k in start until list.size) {
            val f = list[k]
            val n = min(f.size, buf.size - p)
            if (n > 0) {
                System.arraycopy(f, 0, buf, p, n)
                p += n
            }
        }
        return directionFloat(toFloats(buf, 0, p), sr)
    }

    /** 테스트용 — 아주 단순한 사인파 PCM 생성 */
    fun sine(freq: Double, ms: Int, sr: Int = 16000, amp: Double = 0.3): ShortArray {
        val n = sr * ms / 1000
        val out = ShortArray(n)
        for (i in 0 until n) {
            val v = kotlin.math.sin(2.0 * Math.PI * freq * i / sr) * amp * 32767.0
            out[i] = v.toInt().coerceIn(-32768, 32767).toShort()
        }
        return out
    }
}
