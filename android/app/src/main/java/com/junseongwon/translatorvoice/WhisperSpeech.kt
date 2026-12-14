package com.junseongwon.translatorvoice

import android.content.Context
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.util.Log
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sqrt

/**
 * 마이크로 말을 받아 적는다 — 16kHz mono PCM 을 모아 두었다가
 * 말이 끝났다고 판단되면(VAD: 소리 크기 기반) whisper.cpp 로 넘긴다.
 *
 * 페이지(index.html)의 webkitSpeechRecognition 흉내 계약에 맞춰
 * "한 번 시작 = 한 문장" 으로 동작한다:
 *   시작 → srStart, 결과 → srFinal(텍스트), 끝 → srEnd
 * 연속 듣기(🔒 켜놓기·자동 대화)는 페이지가 srEnd 뒤에 다시 시작해 준다.
 */
class WhisperSpeech(private val context: Context) {

    interface Callback {
        fun onResult(text: String)
        fun onNoSpeech()
        fun onError(code: String, message: String)
        fun onEnd()
    }

    companion object {
        private const val TAG = "WhisperSpeech"
        private const val SAMPLE_RATE = 16000
        private const val FRAME = 320                       // 20ms
        /** 말이 끝난 뒤 이만큼 조용하면 문장 끝 — 페이지의 대기속도(#waitSel)와 맞춘다. */
        @Volatile var silenceEndMs: Int = 650
        /** 블루투스 이어폰 우선이면 이어폰 마이크 입력을 받는다 (SCO/VOICE_COMMUNICATION). */
        @Volatile var bluetoothMic: Boolean = false
        private const val MAX_MS = 15_000                   // Whisper 한 창(30초) 안쪽, 길게 말해도 15초에서 끊는다
        private const val MIN_VOICED_MS = 250               // 이보다 짧으면 "못 들었어요" (숨소리·잡음을 발화로 안 친다)
        private const val VOICED_DB = -42.0                 // 이보다 조용하면 말소리 아님 (예전 -50dB 는 방 바닥 소음도 통과했다)
        private const val NOISE_MARGIN_DB = 10.0            // 주변 소음보다 이만큼 커야 발화로 본다
        private const val LEAD_MS = 280                     // 말 시작 직전을 조금 살려 둔다
        private const val TAIL_MS = 380
    }

    @Volatile private var stopRequested = false
    @Volatile private var cancelled = false
    private var record: AudioRecord? = null
    private var worker: Thread? = null

    val isRunning: Boolean get() = worker?.isAlive == true

    /** 녹음을 시작한다. 결과는 콜백으로 (백그라운드 스레드에서) 온다. */
    fun start(langTag: String, callback: Callback) {
        cancel()                                             // 이전 세션이 남아 있으면 정리
        stopRequested = false
        cancelled = false

        val frames = ArrayList<ShortArray>(MAX_MS / 20 + 8)
        worker = Thread({
            runSession(langTag, frames, callback)
        }, "whisper-listen").also { it.start() }
    }

    /** 말이 끝나기를 기다리지 않고 지금까지 들은 것으로 인식한다. */
    fun stop() {
        stopRequested = true
    }

    /** 듣던 것을 버린다 (결과 없음). */
    fun cancel() {
        cancelled = true
        stopRequested = true
        val w = worker
        worker = null
        if (w != null && w.isAlive) {
            try {
                w.join(150)
            } catch (e: InterruptedException) {
                // 무시
            }
        }
        releaseRecorder()
    }

    // ------------------------------------------------------------------ 내부

    private fun runSession(langTag: String, frames: ArrayList<ShortArray>, callback: Callback) {
        val minBuf = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        val bufSize = max(minBuf * 2, FRAME * 8)
        val rec = try {
            @Suppress("MissingPermission")
            AudioRecord(
                if (bluetoothMic) MediaRecorder.AudioSource.VOICE_COMMUNICATION
                else MediaRecorder.AudioSource.VOICE_RECOGNITION,
                SAMPLE_RATE,
                AudioFormat.CHANNEL_IN_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
                bufSize
            )
        } catch (t: Throwable) {
            callback.onError("audio-capture", t.message ?: "audio_record")
            return
        }
        if (rec.state != AudioRecord.STATE_INITIALIZED) {
            rec.release()
            callback.onError("audio-capture", "record_not_initialized")
            return
        }
        record = rec

        try {
            rec.startRecording()
        } catch (t: Throwable) {
            rec.release()
            record = null
            callback.onError("audio-capture", t.message ?: "start_failed")
            return
        }

        var noiseDb = -62.0
        var speechFound = false
        var speechStartMs = 0L
        var lastVoicedMs = 0L
        var voicedMs = 0L
        var elapsedMs = 0L
        var readErrors = 0
        val shorts = ShortArray(FRAME)

        try {
            while (true) {
                val n = try {
                    rec.read(shorts, 0, FRAME)
                } catch (t: Throwable) {
                    -1
                }
                if (n <= 0) {
                    if (stopRequested || cancelled) break
                    readErrors++
                    if (readErrors > 25) {          // 마이크가 다른 앱에 잡혔거나 죽은 경우
                        Log.w(TAG, "마이크 읽기 실패가 계속돼서 중단")
                        break
                    }
                    Thread.sleep(20)
                    continue
                }
                readErrors = 0
                val copy = ShortArray(n)
                System.arraycopy(shorts, 0, copy, 0, n)
                frames.add(copy)

                elapsedMs += n * 1000L / SAMPLE_RATE
                val db = frameDb(copy)
                if (db > noiseDb + NOISE_MARGIN_DB && db > VOICED_DB) {
                    if (!speechFound) {
                        speechFound = true
                        speechStartMs = max(0L, elapsedMs - 100L)
                    }
                    lastVoicedMs = elapsedMs
                    voicedMs += n * 1000L / SAMPLE_RATE
                } else if (!speechFound) {
                    // 말이 시작되기 전에는 바닥 소음을 천천히 따라간다
                    noiseDb = noiseDb * 0.95 + db * 0.05
                }

                if (cancelled || stopRequested) break
                if (!speechFound && elapsedMs >= MAX_MS) break            // 아무 말도 없음
                if (speechFound && elapsedMs - lastVoicedMs >= silenceEndMs) break
                if (elapsedMs >= MAX_MS) break
            }
        } finally {
            try {
                rec.stop()
            } catch (t: Throwable) {
                // 무시
            }
            rec.release()
            if (record === rec) record = null
        }

        if (cancelled) {
            callback.onEnd()
            return
        }

        if (!speechFound || voicedMs < MIN_VOICED_MS) {
            Log.i(TAG, "말이 없음 (voiced=${voicedMs}ms, ${elapsedMs}ms)")
            callback.onNoSpeech()
            callback.onEnd()
            return
        }

        val fromMs = max(0L, speechStartMs - LEAD_MS)
        val toMs = minOf(elapsedMs, lastVoicedMs + TAIL_MS)
        val pcm = toPcmFloat(frames, fromMs, toMs)
        if (pcm.size < SAMPLE_RATE / 4) {
            callback.onNoSpeech()
            callback.onEnd()
            return
        }

        Log.i(TAG, "인식 시작: ${pcm.size * 1000 / SAMPLE_RATE}ms, lang=$langTag")
        val started = System.currentTimeMillis()
        val text = try {
            WhisperEngine.transcribe(pcm, langTag)
        } catch (t: Throwable) {
            Log.w(TAG, "whisper 오류: ${t.message}")
            ""
        }
        Log.i(TAG, "인식 끝 ${System.currentTimeMillis() - started}ms: \"$text\"")

        if (text.isBlank()) {
            callback.onNoSpeech()
        } else {
            callback.onResult(text)
        }
        callback.onEnd()
    }

    private fun frameDb(frame: ShortArray): Double {
        if (frame.isEmpty()) return -90.0
        var sum = 0.0
        for (s in frame) {
            val v = s.toDouble()
            sum += v * v
        }
        val rms = sqrt(sum / frame.size)
        return 20.0 * log10(max(rms, 1.0) / 32768.0)
    }

    private fun toPcmFloat(frames: ArrayList<ShortArray>, fromMs: Long, toMs: Long): FloatArray {
        val fromSample = (fromMs * SAMPLE_RATE / 1000).toInt()
        val toSample = (toMs * SAMPLE_RATE / 1000).toInt()
        val total = max(0, toSample - fromSample)
        val out = FloatArray(total)
        var index = 0
        var written = 0
        for (block in frames) {
            for (i in block.indices) {
                val abs = index + i
                if (abs >= toSample) break
                if (abs >= fromSample && written < total) {
                    out[written++] = block[i] / 32768.0f
                }
            }
            index += block.size
            if (index >= toSample) break
        }
        return if (written == total) out else out.copyOf(written)
    }

    private fun releaseRecorder() {
        val rec = record
        record = null
        if (rec != null) {
            try {
                rec.stop()
            } catch (t: Throwable) {
                // 무시
            }
            try {
                rec.release()
            } catch (t: Throwable) {
                // 무시
            }
        }
    }
}
