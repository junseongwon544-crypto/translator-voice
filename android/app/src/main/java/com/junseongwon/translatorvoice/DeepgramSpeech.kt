package com.junseongwon.translatorvoice

import android.content.Context
import android.media.AudioDeviceInfo
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Build
import android.util.Log
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sqrt

/**
 * v201 ⚡ 직접 마이크 + Deepgram Nova-3 — 구글 SpeechRecognizer 를 거치지 않는다.
 *
 *   · 16kHz mono 16-bit PCM 을 AudioRecord 로 직접 받는다 (삼성 OS 음량 바·'띠리띡' 비프음 없음)
 *   · 말이 끝났다 싶으면(VAD: 소리 크기) 지금까지의 PCM 을 44바이트 WAV 로 감싸
 *     Deepgram Nova-3 에 한 번 POST 한다 — 정확도가 높고 응답이 빠르다(보통 0.5~1.5초)
 *   · 녹음 라우팅·무음 판정은 WhisperSpeech 와 같은 규칙을 쓴다:
 *       음량(스트림 볼륨)은 절대 건드리지 않고 · 오디오 포커스도 잡지 않는다
 *       통화 모드 오디오 상수도 이 파일에서는 쓰지 않는다 (이어폰일 때는 밖에서 VOICE_COMMUNICATION 소스만 쓴다)
 *
 * 페이지(index.html)의 webkitSpeechRecognition 흉내 계약에 맞춰 "한 번 시작 = 한 문장":
 *   시작 → (앱이 srStart) · 결과 → onResult(텍스트) · 끝 → onEnd
 */
class DeepgramSpeech(private val context: Context) {

    interface Callback {
        fun onResult(text: String)
        fun onNoSpeech()
        fun onError(code: String, message: String)
        fun onEnd()
    }

    companion object {
        private const val TAG = "DeepgramSpeech"
        private const val SAMPLE_RATE = 16000
        private const val FRAME = 320                       // 20ms
        /** 말이 끝난 뒤 이만큼 조용하면 문장 끝 (기본 0.7초 — 화면 대기속도와 맞춘다) */
        const val DEFAULT_SILENCE_MS = 700
        /** 말이 끝나지 않아도 이만큼에서 끊는다 (누르고 말하기 최대 35초) */
        const val DEFAULT_MAX_MS = 35_000L
        /** 말이 한 마디도 안 나올 때 이만큼에서 끝낸다 (켜놓기·자동모드가 35초를 기다리지 않게) */
        private const val NO_SPEECH_MAX_MS = 8_000L
        /** 시작 직후 이만큼은 방 소음만 재는 워밍업 */
        private const val WARMUP_MS = 220L
        /** v135 규칙 그대로: 이어폰(SCO) 링크가 실제로 열릴 때까지 녹음을 붙잡지 않는다 */
        private const val BT_LINK_WAIT_MS = 250L
        private const val NOISE_FLOOR_MAX_DB = -50.0
        private const val NOISE_CLAMP_UNTIL_MS = WARMUP_MS + 1500L
        private const val MIN_VOICED_MS = 180
        private const val VOICED_DB = -44.0
        private const val NOISE_MARGIN_DB = 10.0
        private const val VOICED_RUN_FRAMES = 3
        private const val PEAK_MARGIN_DB = 16.0
        private const val NOISE_RISE_MAX_DB = 6.0
        private const val LEAD_MS = 280                     // 말 시작 직전을 조금 살려 둔다
        private const val TAIL_MS = 220
        private const val BT_GAIN = 2.0f                     // 이어폰 마이크는 작게 들어온다
        private const val BT_VAD_SCALE = 0.65f

        private const val ENDPOINT = "https://api.deepgram.com/v1/listen"
        private const val CONNECT_TIMEOUT_MS = 5000
        private const val READ_TIMEOUT_MS = 8000

        /**
         * 화면의 언어 태그(BCP-47)를 Deepgram 언어 코드로 바꾼다.
         *   ko-KR → ko · en-US → en · ja-JP → ja · zh-TW/zh-Hant → zh-TW · zh-CN → zh-CN
         *   th-TH → th · vi-VN → vi · es-ES → es · 그 밖(자동) → multi (Nova-3 다국어)
         */
        fun langFor(langTag: String?): String {
            val t = (langTag ?: "").trim().lowercase()
            if (t.isEmpty()) return "multi"
            return when {
                t.startsWith("ko") -> "ko"
                t.startsWith("en") -> "en"
                t.startsWith("ja") -> "ja"
                t.startsWith("zh") -> if (t.contains("tw") || t.contains("hant") || t.contains("hk")) "zh-TW" else "zh-CN"
                t.startsWith("th") -> "th"
                t.startsWith("vi") -> "vi"
                t.startsWith("es") -> "es"
                else -> "multi"
            }
        }

        /** 테스트(tests/v201)가 이 함수를 그대로 실행해 확인한다 — PCM(Short) → 44바이트 WAV */
        fun wavHeader(dataSize: Int): ByteArray {
            val out = ByteArrayOutputStream(44)
            fun le32(v: Int) {
                out.write(v and 0xFF); out.write((v ushr 8) and 0xFF)
                out.write((v ushr 16) and 0xFF); out.write((v ushr 24) and 0xFF)
            }
            fun le16(v: Int) {
                out.write(v and 0xFF); out.write((v ushr 8) and 0xFF)
            }
            out.write("RIFF".toByteArray(Charsets.US_ASCII))
            le32(36 + dataSize)                                  // 전체 크기 - 8
            out.write("WAVE".toByteArray(Charsets.US_ASCII))
            out.write("fmt ".toByteArray(Charsets.US_ASCII))
            le32(16)                                             // fmt 덩이 크기
            le16(1)                                              // PCM
            le16(1)                                              // mono
            le32(SAMPLE_RATE)
            le32(SAMPLE_RATE * 2)                                // 초당 바이트 (16bit mono)
            le16(2)                                              // 블록 정렬
            le16(16)                                             // 비트 수
            out.write("data".toByteArray(Charsets.US_ASCII))
            le32(dataSize)
            return out.toByteArray()
        }

        /** 테스트가 WAV 를 풀어 볼 수 있게 PCM(Short) → WAV 바이트 */
        fun toWav(pcm: ShortArray): ByteArray {
            val dataSize = pcm.size * 2
            val out = ByteArrayOutputStream(44 + dataSize)
            out.write(wavHeader(dataSize))
            for (s in pcm) {
                out.write(s.toInt() and 0xFF)
                out.write((s.toInt() shr 8) and 0xFF)
            }
            return out.toByteArray()
        }

        /**
         * v201: 태국어 받아쓰기 공백 정리 — 실측(2026-12-18)에서 Nova-3 가 태국어를
         *   'สวัส ดี ครับ ไป สนา ม บ น …' 처럼 음절마다 띄어 놓아 낱말이 중간에서 끊겼다
         *   (태국어는 낱말 사이에 공백을 쓰지 않는다). 태국 글자끼리 사이의 공백만 지워
         *   'สวัสดีครับไปสนามบินสุวรรณภูมิเท่าไหร่ครับ' 로 되돌린다.
         *   · 라틴 글자·숫자 옆의 공백은 그대로 둔다 ("ห้อง 305" → 그대로)
         *   · 다른 언어는 손대지 않는다 (일본어·중국어는 깨끗하게 돌아왔다)
         */
        fun cleanupTranscript(lang: String, text: String): String {
            if (lang != "th") return text.trim()
            val sb = StringBuilder(text.length)
            for (i in text.indices) {
                val c = text[i]
                if ((c == ' ' || c == '\u00A0') && i > 0 && i + 1 < text.length &&
                    isThai(text[i - 1]) && isThai(text[i + 1])
                ) {
                    continue
                }
                sb.append(c)
            }
            return sb.toString().trim()
        }

        /** 태국 문자 범위(U+0E00~U+0E7F) */
        fun isThai(c: Char): Boolean = c in '\u0E00'..'\u0E7F'
    }

    @Volatile private var stopRequested = false
    @Volatile private var cancelled = false
    private var record: AudioRecord? = null
    private var worker: Thread? = null
    @Volatile private var conn: HttpURLConnection? = null

    /** v131 규칙: 워커와 cancel() 이 같은 레코더를 두 번 놓지 않게 한 번만 닫는다 */
    private val closedRecorders = java.util.Collections.newSetFromMap(
        java.util.WeakHashMap<AudioRecord, Boolean>()
    )

    val isRunning: Boolean get() = worker?.isAlive == true

    /**
     * 한 문장 듣는다.
     * @param apiKey   Deepgram 키 (사용자가 넣은 키 → BuildConfig 순서로 고른 값)
     * @param langTag  화면의 언어 태그 (ko-KR 등)
     * @param silenceMs 말이 끝난 뒤 조용해야 하는 시간
     * @param maxMs    최대 녹음 길이
     */
    fun start(
        apiKey: String,
        langTag: String,
        callback: Callback,
        silenceMs: Int = DEFAULT_SILENCE_MS,
        maxMs: Long = DEFAULT_MAX_MS
    ) {
        cancel()
        stopRequested = false
        cancelled = false
        val key = apiKey.trim()
        val frames = ArrayList<ShortArray>(maxMs.toInt() / 20 + 8)
        worker = Thread({
            runSession(key, langTag, frames, callback, silenceMs.toLong(), maxMs)
        }, "deepgram-listen").also { it.start() }
    }

    /** 말이 끝나기를 기다리지 않고 지금까지 들은 것으로 인식한다 (누르고 말하기에서 손을 뗄 때). */
    fun stop() {
        stopRequested = true
    }

    /** 듣던 것을 버린다 (결과 없음). */
    fun cancel() {
        cancelled = true
        stopRequested = true
        try {
            conn?.disconnect()
        } catch (t: Throwable) {
            // 무시
        }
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

    private fun runSession(
        apiKey: String,
        langTag: String,
        frames: ArrayList<ShortArray>,
        callback: Callback,
        silenceMs: Long,
        maxMs: Long
    ) {
        if (apiKey.isBlank()) {
            callback.onError("deepgram-key", "no_key")
            callback.onEnd()
            return
        }
        // 이어폰 마이크면 SCO 링크가 실제로 열린 뒤에 녹음을 시작한다 (WhisperSpeech 와 같은 규칙)
        if (WhisperSpeech.bluetoothMic) waitForBluetoothLink()
        val minBuf = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        val bufSize = max(minBuf * 2, FRAME * 8)
        val rec = try {
            @Suppress("MissingPermission")
            AudioRecord(
                if (WhisperSpeech.bluetoothMic) MediaRecorder.AudioSource.VOICE_COMMUNICATION
                else MediaRecorder.AudioSource.VOICE_RECOGNITION,
                SAMPLE_RATE,
                AudioFormat.CHANNEL_IN_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
                bufSize
            )
        } catch (t: Throwable) {
            callback.onError("audio-capture", t.message ?: "audio_record")
            callback.onEnd()
            return
        }
        if (rec.state != AudioRecord.STATE_INITIALIZED) {
            rec.release()
            callback.onError("audio-capture", "record_not_initialized")
            callback.onEnd()
            return
        }
        record = rec
        if (WhisperSpeech.bluetoothMic) preferBluetoothInput(rec)
        try {
            rec.startRecording()
        } catch (t: Throwable) {
            closeRecorder(rec)
            record = null
            callback.onError("audio-capture", t.message ?: "start_failed")
            callback.onEnd()
            return
        }

        var noiseDb = -62.0
        var noiseSeeded = false
        var warmedUp = false
        val btTuned = WhisperSpeech.bluetoothMic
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
                    if (readErrors > 25) {
                        Log.w(TAG, "마이크 읽기 실패가 계속돼서 중단")
                        break
                    }
                    Thread.sleep(20)
                    continue
                }
                readErrors = 0
                val copy = ShortArray(n)
                System.arraycopy(shorts, 0, copy, 0, n)
                if (btTuned) applyBluetoothGain(copy)
                frames.add(copy)

                val frameMs = n * 1000L / SAMPLE_RATE
                elapsedMs += frameMs
                val db = frameDb(copy)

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
                        if (voicedRun >= VOICED_RUN_FRAMES) {
                            speechFound = true
                            peakDb = candPeakDb
                            speechStartMs = max(0L, voicedRunStartMs - 60L)
                            speechNoiseCapDb = noiseDb + NOISE_RISE_MAX_DB
                            Log.i(TAG, "말 시작 noise=$noiseDb peak=$peakDb")
                        }
                    }
                    lastVoicedMs = elapsedMs
                } else {
                    voicedRun = 0
                    if (!speechFound) {
                        noiseDb = if (db < noiseDb) noiseDb * 0.6 + db * 0.4
                                  else noiseDb * 0.95 + db * 0.05
                        if (elapsedMs < NOISE_CLAMP_UNTIL_MS && noiseDb > NOISE_FLOOR_MAX_DB) {
                            noiseDb = NOISE_FLOOR_MAX_DB
                        }
                    } else if (db < noiseDb + NOISE_MARGIN_DB && db < VOICED_DB && noiseDb < speechNoiseCapDb) {
                        noiseDb = noiseDb * 0.95 + db * 0.05
                        if (noiseDb > speechNoiseCapDb) noiseDb = speechNoiseCapDb
                    }
                }

                if (cancelled || stopRequested) break
                if (!speechFound && elapsedMs >= NO_SPEECH_MAX_MS) break
                if (speechFound && elapsedMs - lastVoicedMs >= silenceMs) break
                if (elapsedMs >= maxMs) break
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
        // 숨소리·멀리서 나는 소리는 올리지 않는다 (요금·오인식 방지)
        if (peakDb < noiseDb + peakMarginDb) {
            Log.i(TAG, "말소리가 약함 (peak=$peakDb, noise=$noiseDb, voiced=${voicedMs}ms)")
            callback.onNoSpeech()
            callback.onEnd()
            return
        }

        val fromMs = max(0L, speechStartMs - LEAD_MS)
        val toMs = minOf(elapsedMs, lastVoicedMs + TAIL_MS)
        val pcm = toPcm16(frames, fromMs, toMs)
        if (pcm.size < SAMPLE_RATE / 4) {                     // 250ms 보다 짧으면 버린다
            callback.onNoSpeech()
            callback.onEnd()
            return
        }
        if (cancelled) {
            callback.onEnd()
            return
        }

        val dgLang = langFor(langTag)
        val audioMs = pcm.size * 1000L / SAMPLE_RATE
        Log.i(TAG, "인식 시작: ${audioMs}ms, lang=$dgLang")
        val started = System.currentTimeMillis()
        val text = try {
            transcribe(apiKey, dgLang, pcm)
        } catch (t: Throwable) {
            Log.w(TAG, "deepgram 오류: ${t.message}")
            if (!cancelled) {
                callback.onError("deepgram-error", t.message ?: "error")
                callback.onEnd()
            } else {
                callback.onEnd()
            }
            return
        }
        Log.i(TAG, "인식 끝 ${System.currentTimeMillis() - started}ms: \"$text\"")

        if (cancelled) {
            callback.onEnd()
            return
        }
        if (text.isBlank()) {
            callback.onNoSpeech()
        } else {
            callback.onResult(text)
        }
        callback.onEnd()
    }

    /**
     * WAV 한 덩이를 Deepgram Nova-3 에 POST 하고 transcript 만 꺼낸다.
     *  · 2xx 가 아니면 IOException 처럼 던져 위에서 onError → 앱이 구글 인식기로 넘어간다
     *  · connectTimeout 5초 · readTimeout 8초 — 인식이 영영 매달리지 않는다
     */
    private fun transcribe(apiKey: String, dgLang: String, pcm: ShortArray): String {
        val body = toWav(pcm)
        val url = URL(
            "$ENDPOINT?model=nova-3&language=$dgLang&smart_format=true&punctuate=true"
        )
        val c = (url.openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            connectTimeout = CONNECT_TIMEOUT_MS
            readTimeout = READ_TIMEOUT_MS
            doOutput = true
            setRequestProperty("Authorization", "Token $apiKey")
            setRequestProperty("Content-Type", "audio/wav")
            setRequestProperty("User-Agent", "JuneBee/2.0.1 (Android)")
            setFixedLengthStreamingMode(body.size)
        }
        conn = c
        try {
            c.outputStream.use { it.write(body) }
            val code = c.responseCode
            if (code !in 200..299) {
                val detail = try {
                    c.errorStream?.bufferedReader()?.use { it.readText() }?.take(200) ?: ""
                } catch (t: Throwable) {
                    ""
                }
                Log.w(TAG, "deepgram HTTP $code $detail")
                throw IllegalStateException("http_$code")
            }
            val json = c.inputStream.bufferedReader().use { it.readText() }
            val obj = JSONObject(json)
            val raw = obj.optJSONObject("results")
                ?.optJSONArray("channels")
                ?.optJSONObject(0)
                ?.optJSONArray("alternatives")
                ?.optJSONObject(0)
                ?.optString("transcript", "") ?: ""
            return cleanupTranscript(dgLang, raw)
        } finally {
            if (conn === c) conn = null
            try {
                c.disconnect()
            } catch (t: Throwable) {
                // 무시
            }
        }
    }

    /** v135 규칙: 이어폰 입력 장치를 AudioRecord 에 직접 지정한다 */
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

    /** v135 규칙: SCO 링크가 실제로 열렸는지 최대 BT_LINK_WAIT_MS 동안 확인한다 */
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

    /** v146 규칙: 이어폰 마이크의 작은 소리를 2배로 (Short 범위로 클리핑) */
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

    /** 말한 구간만 잘라 PCM(Short) 로 — WAV 로 감싸 올리면 침묵·잡음이 빠져 더 빠르고 정확하다 */
    private fun toPcm16(frames: ArrayList<ShortArray>, fromMs: Long, toMs: Long): ShortArray {
        val fromSample = (fromMs * SAMPLE_RATE / 1000).toInt()
        val toSample = (toMs * SAMPLE_RATE / 1000).toInt()
        val total = max(0, toSample - fromSample)
        if (total <= 0) return ShortArray(0)
        val out = ShortArray(total)
        var index = 0
        var written = 0
        for (block in frames) {
            for (i in block.indices) {
                val abs = index + i
                if (abs >= toSample) break
                if (abs >= fromSample && written < total) {
                    out[written++] = block[i]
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
