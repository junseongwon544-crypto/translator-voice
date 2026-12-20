package com.junseongwon.translatorvoice

import android.content.Context
import android.media.AudioDeviceInfo
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Build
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

    /** v278 🇰🇷 마지막 인식 문장의 말 끝 억양 — "rising" / "falling" / "flat" (MainActivity 가 srPitch 로 넘긴다) */
    @Volatile var lastPitchDir: String = "flat"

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
        @Volatile var silenceEndMs: Int = 700   // v152: 기본 대기 0.7초
        /** 블루투스 이어폰 우선이면 이어폰 마이크 입력을 받는다 (SCO/VOICE_COMMUNICATION). */
        @Volatile var bluetoothMic: Boolean = false
        /** 말이 끝나지 않아도 이만큼에서 끊는다 — 10·15초는 번역까지 너무 오래 기다리게 했다 (v111).
         *  v121: 페이지가 이 값을 "누르고 말하는 동안"의 무음시간으로 그대로 넘긴다(setSilenceMs 상한).
         *  v184: 누르고 말하기 최대 35초 · 무음 12초로 늘리면서 상한도 35초로 — 8초로는 긴 문장이
         *        중간에서 끊겨 조각으로 나뉘었다. 말이 아예 시작되지 않을 때는 NO_SPEECH_MAX_MS 에서 끝낸다. */
        internal const val MAX_MS = 35_000
        /** 말이 한 마디도 안 나올 때 이만큼에서 끝낸다 (예전 MAX_MS — 켜놓기·자동모드가 35초를 기다리지 않게). */
        private const val NO_SPEECH_MAX_MS = 8_000
        /** 시작 직후 이만큼은 방 소음만 재는 워밍업 — 첫 프레임에 말로 오인해 소음 측정이 멈추는 것을 막는다. */
        private const val WARMUP_MS = 220L
        /** v135: 이어폰(SCO) 링크가 실제로 열릴 때까지 녹음을 붙잡지 않는다 — 최대 이만큼만 기다린다. */
        private const val BT_LINK_WAIT_MS = 250L
        /** 소음 바닥은 이보다 크게 잡지 않는다 — 워밍업이 말소리로 오염돼도 첫 문장을 놓치지 않게. */
        private const val NOISE_FLOOR_MAX_DB = -50.0
        private const val NOISE_CLAMP_UNTIL_MS = WARMUP_MS + 1500L
        private const val MIN_VOICED_MS = 180               // 이보다 짧으면 "못 들었어요" (숨소리·잡음을 발화로 안 친다)
        private const val VOICED_DB = -40.0                 // v235: -44 → -40 — TV·옆방 소리를 말로 보지 않게 (가까운 목소리는 넉넉히 넘는다)
        private const val NOISE_MARGIN_DB = 10.0            // 주변 소음보다 이만큼 커야 발화로 본다
        private const val VOICED_RUN_FRAMES = 3             // 20ms×3 = 60ms 연속돼야 말로 친다 (말 첫소리·짧은 음절을 놓치지 않게)
        private const val PEAK_MARGIN_DB = 16.0             // 실제 말소리는 잰 소음보다 이만큼은 커야 한다
        private const val NOISE_RISE_MAX_DB = 6.0           // 말이 시작된 뒤 주변음이 커져도 이만큼(+6dB)까지만 따라간다
        private const val LEAD_MS = 280                     // 말 시작 직전을 조금 살려 둔다
        private const val TAIL_MS = 220
        /**
         * v146: 블루투스 이어폰(HFP/SCO) 마이크는 폰 마이크보다 6~10dB 작게 들어온다 —
         *   녹음 PCM 에 이만큼 소프트웨어 게인을 곱해(Short 범위로 클리핑) VAD·Whisper 가 작은 말도 잡게 한다.
         */
        private const val BT_GAIN = 2.0f
        /**
         * v146: 블루투스에서는 VAD 임계값(소음 대비 여유·최소 음량 여유)을 이 배로 낮춰 더 민감하게 본다 —
         *   게인을 줘도 이어폰의 작은 말소리는 주변 소음과 차이가 작아 예전 기준(10·16dB)으로는 무음으로 놓쳤다.
         */
        private const val BT_VAD_SCALE = 0.65f
    }

    @Volatile private var stopRequested = false
    @Volatile private var cancelled = false
    private var record: AudioRecord? = null
    private var worker: Thread? = null

    /**
     * v131: cancel() 은 워커 스레드가 아직 read() 를 붙잡고 있을 때도 AudioRecord 를 놓는다.
     * 그러면 워커의 finally 와 cancel() 이 같은 레코더를 두 번 release 하며 IOException·
     * IllegalStateException(드물게 네이티브 크래시)로 이어질 수 있어, 레코더마다 한 번만 놓게 적어 둔다.
     */
    private val closedRecorders = java.util.Collections.newSetFromMap(
        java.util.WeakHashMap<AudioRecord, Boolean>()
    )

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
        // v131: 워커가 아직 read() 를 붙잡고 있어도 같은 레코더를 두 번 놓지 않는다 (closeRecorder 가 한 번만).
        //       시작 실패·이미 끝난 세션의 레코더가 남아 있으면 여기서 정리한다.
        releaseRecorder()
    }

    // ------------------------------------------------------------------ 내부

    private fun runSession(langTag: String, frames: ArrayList<ShortArray>, callback: Callback) {
        // v135: 이어폰 마이크면 SCO 오디오 링크가 실제로 열린 뒤에 녹음을 시작한다.
        //   setCommunicationDevice/startBluetoothSco 직후에는 링크가 아직 안 열려 있어
        //   녹음을 먼저 시작하면 무음 PCM 만 들어온다.
        if (bluetoothMic) waitForBluetoothLink()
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

        // v135: 갤럭시 등 일부 기기는 소스만 VOICE_COMMUNICATION 으로 둬도 폰 마이크로 잡는다 —
        //   이어폰(SCO/BLE) 입력 장치를 직접 지정해 준다 (API 23+, minSdk 24).
        if (bluetoothMic) preferBluetoothInput(rec)

        try {
            rec.startRecording()
        } catch (t: Throwable) {
            rec.release()
            record = null
            callback.onError("audio-capture", t.message ?: "start_failed")
            return
        }

        var noiseDb = -62.0
        var noiseSeeded = false
        var warmedUp = false
        // v146: 이어폰 마이크는 음량이 작다 — 발화 판정을 민감하게(0.65배) 하고 PCM 은 2배로 키운다.
        //   (세션 시작 시점의 라우팅 상태로 한 번만 정한다 — 듣는 도중에 값이 뒤바뀌지 않게)
        val btTuned = bluetoothMic
        val marginDb = if (btTuned) NOISE_MARGIN_DB * BT_VAD_SCALE else NOISE_MARGIN_DB
        val peakMarginDb = if (btTuned) PEAK_MARGIN_DB * BT_VAD_SCALE else PEAK_MARGIN_DB
        var speechFound = false
        var speechStartMs = 0L
        var voicedRun = 0
        var voicedRunStartMs = 0L
        var candPeakDb = -90.0
        var peakDb = -90.0
        var lastVoicedMs = 0L
        var voicedMs = 0L
        var elapsedMs = 0L
        var speechNoiseCapDb = -90.0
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
                if (btTuned) applyBluetoothGain(copy)     // v146: 이어폰의 작은 소리를 키운다
                frames.add(copy)

                val frameMs = n * 1000L / SAMPLE_RATE
                elapsedMs += frameMs
                val db = frameDb(copy)

                // ① 워밍업: 시작 직후(WARMUP_MS)에는 방 소음만 잰다.
                //    예전에는 -62dB 에서 시작해 첫 프레임의 작은 소리에도 곧바로 말로 잡혀
                //    소음 측정이 얼어붙었고, 그 바람에 방 안 웅웅거림이 계속 "말하는 중"으로
                //    남아 15초를 꽉 채운 뒤에야 Whisper 로 넘어갔다(대기속도 설정이 무의미해짐).
                //    평균이 아니라 '가장 조용했던 순간'을 잡아서, 첫 프레임이 큰 소리여도 틀어지지 않게 한다.
                if (!warmedUp) {
                    if (!noiseSeeded) {
                        noiseDb = db
                        noiseSeeded = true
                    } else if (db < noiseDb) {
                        noiseDb = db
                    }
                    if (elapsedMs >= WARMUP_MS) {
                        warmedUp = true
                        if (noiseDb > NOISE_FLOOR_MAX_DB) noiseDb = NOISE_FLOOR_MAX_DB
                    }
                    if (cancelled || stopRequested) break
                    if (elapsedMs >= NO_SPEECH_MAX_MS) break
                    continue
                }

                // ② 소음보다 확실히 큰 소리만 발화 후보로 본다.
                val voicedFrame = db > noiseDb + marginDb && db > VOICED_DB
                if (voicedFrame) {
                    voicedMs += frameMs
                    if (speechFound) {
                        if (db > peakDb) peakDb = db
                    } else {
                        if (voicedRun == 0) {
                            voicedRunStartMs = max(0L, elapsedMs - frameMs)
                            candPeakDb = db
                        } else if (db > candPeakDb) {
                            candPeakDb = db
                        }
                        voicedRun++
                        // ③ 100ms(5프레임) 이상 연속돼야 진짜 말로 인정한다.
                        if (voicedRun >= VOICED_RUN_FRAMES) {
                            speechFound = true
                            peakDb = candPeakDb
                            speechStartMs = max(0L, voicedRunStartMs - 60L)
                            speechNoiseCapDb = noiseDb + NOISE_RISE_MAX_DB
                            Log.i(TAG, "말 시작 noise=" + noiseDb + " peak=" + peakDb)
                        }
                    }
                    lastVoicedMs = elapsedMs
                } else {
                    voicedRun = 0
                    if (!speechFound) {
                        // 말이 시작되기 전에는 바닥 소음을 따라간다.
                        // 조용해지면 빨리, 커지면 천천히 (방 안 소음이 올라가도 말은 계속 잡히게).
                        noiseDb = if (db < noiseDb) noiseDb * 0.6 + db * 0.4
                                  else noiseDb * 0.95 + db * 0.05
                        if (elapsedMs < NOISE_CLAMP_UNTIL_MS && noiseDb > NOISE_FLOOR_MAX_DB) {
                            noiseDb = NOISE_FLOOR_MAX_DB
                        }
                    } else if (db < noiseDb + NOISE_MARGIN_DB && db < VOICED_DB && noiseDb < speechNoiseCapDb) {
                        // 말이 시작된 뒤에도 '말소리로 안 칠 만큼' 조용한 순간에는 주변 소음을 따라간다.
                        // 시끄러운 거리에서는 주변음이 계속 임계값을 넘어 말이 끝난 걸 못 알아채고
                        // 8초를 꽉 채운 뒤에야 번역했으니, 주변음이 올라가면 최대 +6dB 까지만 따라 올린다.
                        noiseDb = noiseDb * 0.95 + db * 0.05
                        if (noiseDb > speechNoiseCapDb) noiseDb = speechNoiseCapDb
                    }
                }

                if (cancelled || stopRequested) break
                if (!speechFound && elapsedMs >= NO_SPEECH_MAX_MS) break          // 아무 말도 없음 (v184: 8초)
                if (speechFound && elapsedMs - lastVoicedMs >= silenceEndMs) break
                if (elapsedMs >= MAX_MS) break
            }
        } finally {
            closeRecorder(rec)
            if (record === rec) record = null
        }

        if (cancelled) {
            callback.onEnd()
            return
        }

        if (!speechFound || voicedMs < MIN_VOICED_MS) {
            Log.i(TAG, "말이 없음 (voiced=${voicedMs}ms, ${elapsedMs}ms, noise=$noiseDb)")
            callback.onNoSpeech()
            callback.onEnd()
            return
        }

        // ④ 소리 자체가 작았던 경우(숨소리·멀리서 나는 소리·잡음)는 Whisper 에 넣지 않는다.
        //    Whisper 는 조용한 소리를 넣으면 지어내기 때문에, 여기서 먼저 막는다.
        if (peakDb < noiseDb + peakMarginDb) {
            Log.i(TAG, "말소리가 약함 (peak=$peakDb, noise=$noiseDb, voiced=${voicedMs}ms)")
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

        /* v278 🇰🇷 말 끝 억양(피치) — 발화 PCM 의 끝 0.35초 vs 앞 0.35초 → rising/falling/flat */
        lastPitchDir = try { PitchTail.directionFloat(pcm, SAMPLE_RATE) } catch (t: Throwable) { "flat" }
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

    /**
     * v135: 이어폰 입력 장치(TYPE_BLUETOOTH_SCO / TYPE_BLE_HEADSET)를 찾아 AudioRecord 의
     * 입력으로 직접 지정한다 — 소스(VOICE_COMMUNICATION)만으로는 폰 마이크로 빠지는 기기가 있다.
     */
    private fun preferBluetoothInput(rec: AudioRecord) {
        try {
            val am = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
            val input = am.getDevices(AudioManager.GET_DEVICES_INPUTS).firstOrNull { d ->
                d.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                    (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
                        d.type == AudioDeviceInfo.TYPE_BLE_HEADSET)
            }
            if (input == null) {
                Log.w(TAG, "이어폰 입력 장치를 못 찾음 — 통화 장치·SCO 상태를 확인해야 한다")
                return
            }
            val ok = rec.setPreferredDevice(input)
            Log.i(TAG, "이어폰 마이크 입력 지정: ${input.productName} ok=$ok")
        } catch (t: Throwable) {
            Log.w(TAG, "이어폰 마이크 입력 지정 실패: ${t.message}")
        }
    }

    /**
     * v135: SCO 통화 링크가 실제로 열렸는지 최대 BT_LINK_WAIT_MS 동안 확인한다 (열리면 바로 녹음 시작).
     *  · API 31+ : AudioManager.communicationDevice 가 잡혔는지
     *  · API <31 : isBluetoothScoOn
     */
    private fun waitForBluetoothLink() {
        val am = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
        val deadline = System.currentTimeMillis() + BT_LINK_WAIT_MS
        while (System.currentTimeMillis() < deadline) {
            if (cancelled || stopRequested) return
            val ready = try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    am.communicationDevice != null
                } else {
                    @Suppress("DEPRECATION")
                    am.isBluetoothScoOn
                }
            } catch (t: Throwable) {
                false
            }
            if (ready) return
            try {
                Thread.sleep(25)
            } catch (e: InterruptedException) {
                return
            }
        }
        Log.w(TAG, "이어폰 링크 대기 초과 — 그래도 녹음을 시작한다")
    }

    /**
     * v146: 블루투스 이어폰 마이크로 들어온 PCM 에 2배 게인을 준다.
     *  · 이어폰(HFP/SCO) 입력은 폰 마이크보다 음량이 작아 VAD 가 무음으로 놓치고 Whisper 도 흘려 듣는다
     *  · Short 범위로 클리핑해 넘치지 않는다 (크게 말해도 찌그러지지 않게)
     */
    private fun applyBluetoothGain(frame: ShortArray) {
        val lo = Short.MIN_VALUE.toInt()
        val hi = Short.MAX_VALUE.toInt()
        for (i in frame.indices) {
            val v = (frame[i] * BT_GAIN).toInt()
            frame[i] = (if (v > hi) hi else if (v < lo) lo else v).toShort()
        }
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
        closeRecorder(rec)
    }

    /** 레코더 하나를 한 번만 멈추고 놓는다 (워커 스레드·cancel() 이 동시에 불러도 안전). */
    private fun closeRecorder(rec: AudioRecord?) {
        if (rec == null) return
        synchronized(closedRecorders) {
            if (closedRecorders.contains(rec)) return
            closedRecorders.add(rec)
        }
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
