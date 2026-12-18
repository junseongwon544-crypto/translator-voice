package com.junseongwon.translatorvoice

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioPlaybackCaptureConfiguration
import android.media.AudioRecord
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.util.Log
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sqrt

/**
 * v232 🎧 🎓 유튜브 학습 — 노스피커(이어폰 낀 채로도 OK) 내부 오디오 캡처 + 오프라인 Whisper(0원).
 *
 *  · Android 10+ (API 29) MediaProjection + AudioPlaybackCaptureConfiguration(USAGE_MEDIA) 로
 *    스피커를 틀지 않고도 유튜브 플레이어(다른 앱·웹뷰 모두)의 내부 오디오를 16kHz mono PCM 으로 직접 받는다.
 *  · 실시간 에너지(RMS) 로 말이 시작되고 → 한 문장이 끝날 만큼 조용해지면(기본 650ms, 최대 8초)
 *    ① 즉시 페이지에 window.jb232YtPauseNow() 를 보내 영상을 멈추고
 *    ② 모은 PCM 을 WhisperEngine(whisper.cpp, 기기 안 · 0원 · 인터넷 불필요)로 전사해
 *       window.jb232YtOnSentence(text, lang) 로 넘긴다 (페이지가 번역·문장 기록 노트에 저장).
 *  · 절대 Deepgram 등 유료 API 를 부르지 않는다 (원가 0원).
 *  · 사용자가 화면/오디오 캡처를 거절했거나, Android 9 이하거나, 영상이 캡처를 막아
 *    무음(0)만 들어오면 에러로 죽지 않고 window.jb232YtAudioEvent(kind) 로 안내한 뒤 스스로 종료한다.
 */
class YoutubeAudioCaptureService : Service() {

    companion object {
        private const val TAG = "YoutubeAudioCapture"
        const val CHANNEL_ID = "june_bee_yt_audio_capture"
        const val NOTIF_ID = 71073
        const val ACTION_START = "com.junseongwon.translatorvoice.START_YT_AUDIO_CAPTURE"
        const val ACTION_STOP = "com.junseongwon.translatorvoice.STOP_YT_AUDIO_CAPTURE"
        const val EXTRA_RESULT_CODE = "yt_result_code"
        const val EXTRA_RESULT_DATA = "yt_result_data"
        const val EXTRA_LANG = "yt_lang"

        const val SAMPLE_RATE = 16000
        private const val FRAME = 320                    // 20ms @16kHz mono
        /** 한 문장이 끝났다고 보는 침묵 길이 (550~700ms) */
        @Volatile var silenceEndMs: Int = 650
        /** 말이 이어져도 이만큼에서 문장을 끊는다 */
        private const val MAX_SENTENCE_MS = 8_000
        private const val MIN_VOICED_MS = 180
        private const val LEAD_MS = 260
        private const val TAIL_MS = 220
        private const val VOICED_DB = -48.0
        private const val NOISE_MARGIN_DB = 8.0
        private const val NOISE_FLOOR_MAX_DB = -50.0
        private const val NOISE_FLOOR_MIN_DB = -70.0
        /** 캡처 시작 뒤 이만큼 지나도록 소리가 한 번도 안 들어오면(정확히 0) 캡처 제한으로 본다 */
        private const val SILENT_CHECK_MS = 10_000

        /** 페이지가 유튜브 플레이어 재생 상태를 알려 준다 (무음 판단은 재생 중일 때만) */
        @Volatile var playerPlaying: Boolean = true
        /** 화면 표시용 상태 — 지금 내부 소리를 듣고 있는지 */
        @Volatile var running: Boolean = false
            private set

        fun start(ctx: Context, resultCode: Int, data: Intent, lang: String): Boolean {
            return try {
                val i = Intent(ctx, YoutubeAudioCaptureService::class.java).apply {
                    action = ACTION_START
                    putExtra(EXTRA_RESULT_CODE, resultCode)
                    putExtra(EXTRA_RESULT_DATA, data)
                    putExtra(EXTRA_LANG, lang)
                }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) ctx.startForegroundService(i)
                else ctx.startService(i)
                true
            } catch (e: Exception) {
                Log.w(TAG, "start 실패: ${e.message}")
                false
            }
        }

        fun stop(ctx: Context) {
            try {
                ctx.stopService(Intent(ctx, YoutubeAudioCaptureService::class.java))
            } catch (e: Exception) {
                Log.w(TAG, "stop 실패: ${e.message}")
            }
        }
    }

    private var projection: MediaProjection? = null
    private var record: AudioRecord? = null
    private var captureThread: Thread? = null
    @Volatile private var stopRequested = false
    private val finishing = AtomicBoolean(false)
    private val transcribeExecutor = Executors.newSingleThreadExecutor { r -> Thread(r, "yt-whisper-transcribe") }
    private var langTag = "auto"

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            Log.i(TAG, "알림에서 끄기")
            finishStop(true)
            return START_NOT_STICKY
        }
        if (running) {
            Log.i(TAG, "이미 내부 오디오를 듣는 중")
            return START_NOT_STICKY
        }
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) {
            MainActivity.dispatchYtAudioEvent("unsupported", "")
            stopSelf()
            return START_NOT_STICKY
        }
        val resultCode = intent?.getIntExtra(EXTRA_RESULT_CODE, 0) ?: 0
        val data: Intent? = if (Build.VERSION.SDK_INT >= 33) {
            intent?.getParcelableExtra(EXTRA_RESULT_DATA, Intent::class.java)
        } else {
            @Suppress("DEPRECATION")
            intent?.getParcelableExtra(EXTRA_RESULT_DATA)
        }
        langTag = (intent?.getStringExtra(EXTRA_LANG) ?: "auto").ifBlank { "auto" }
        if (resultCode == 0 || data == null) {
            Log.w(TAG, "MediaProjection 결과가 없음 (권한 거절)")
            MainActivity.dispatchYtAudioEvent("denied", "")
            stopSelf()
            return START_NOT_STICKY
        }
        createChannel()
        if (!startForegroundCompat()) {
            MainActivity.dispatchYtAudioEvent("error", "")
            stopSelf()
            return START_NOT_STICKY
        }
        running = true
        stopRequested = false
        finishing.set(false)
        playerPlaying = true
        try {
            val mpm = getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            val mp = mpm.getMediaProjection(resultCode, data)
            if (mp == null) {
                Log.w(TAG, "MediaProjection 이 null")
                MainActivity.dispatchYtAudioEvent("error", "")
                finishStop(false)
                return START_NOT_STICKY
            }
            mp.registerCallback(object : MediaProjection.Callback() {
                override fun onStop() {
                    Log.i(TAG, "MediaProjection onStop (사용자가 중지)")
                    finishStop(true)
                }
            }, Handler(Looper.getMainLooper()))
            projection = mp
            // 오프라인 Whisper(0원) 준비 — 이미 준비되어 있으면 그대로
            try { WhisperEngine.preload(applicationContext) } catch (t: Throwable) {
                Log.w(TAG, "Whisper preload 실패: ${t.message}")
            }
            startCapture(mp)
        } catch (t: Throwable) {
            Log.w(TAG, "MediaProjection 시작 실패: ${t.message}")
            MainActivity.dispatchYtAudioEvent("error", "")
            finishStop(false)
        }
        return START_NOT_STICKY
    }

    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try {
                val nm = getSystemService(NotificationManager::class.java)
                if (nm != null && nm.getNotificationChannel(CHANNEL_ID) == null) {
                    val ch = NotificationChannel(
                        CHANNEL_ID,
                        "June bee 유튜브 학습",
                        NotificationManager.IMPORTANCE_LOW
                    )
                    ch.description = "영상 소리를 듣고 한 문장이 끝나면 자동으로 멈춰 번역해요"
                    ch.setShowBadge(false)
                    nm.createNotificationChannel(ch)
                }
            } catch (e: Exception) {
                Log.w(TAG, "channel: ${e.message}")
            }
        }
    }

    private fun pendingFlags(): Int {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        } else {
            PendingIntent.FLAG_UPDATE_CURRENT
        }
    }

    private fun buildNotification(): Notification {
        val open = Intent(this, MainActivity::class.java).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
        }
        val pi = PendingIntent.getActivity(this, 0, open, pendingFlags())
        val stopIntent = Intent(this, YoutubeAudioCaptureService::class.java).apply { action = ACTION_STOP }
        val stopPi = PendingIntent.getService(this, 1, stopIntent, pendingFlags())
        val b = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
        return b
            .setContentTitle("🎧 영상 소리 듣는 중 · 한 문장 끝나면 자동 멈춤")
            .setContentText("🎓 유튜브 학습 · 0원 오프라인 Whisper")
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentIntent(pi)
            .addAction(0, "끄기", stopPi)
            .setOngoing(true)
            .build()
    }

    private fun startForegroundCompat(): Boolean {
        val n = buildNotification()
        if (Build.VERSION.SDK_INT >= 29) {
            try {
                startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
                return true
            } catch (e: Exception) {
                Log.w(TAG, "startForeground mediaProjection: ${e.message}")
            }
        }
        return try {
            startForeground(NOTIF_ID, n)
            true
        } catch (e: Exception) {
            Log.w(TAG, "startForeground: ${e.message}")
            false
        }
    }

    private fun startCapture(mp: MediaProjection) {
        captureThread = Thread({ runCapture(mp) }, "yt-audio-capture").also { it.start() }
    }

    private fun runCapture(mp: MediaProjection) {
        var recOpt: AudioRecord? = null
        try {
            val config = AudioPlaybackCaptureConfiguration.Builder(mp)
                .addMatchingUsage(AudioAttributes.USAGE_MEDIA)
                .addMatchingUsage(AudioAttributes.USAGE_GAME)
                .addMatchingUsage(AudioAttributes.USAGE_UNKNOWN)
                .build()
            val format = AudioFormat.Builder()
                .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                .setSampleRate(SAMPLE_RATE)
                .setChannelMask(AudioFormat.CHANNEL_IN_MONO)
                .build()
            val minBuf = AudioRecord.getMinBufferSize(
                SAMPLE_RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT
            )
            val bufSize = max(minBuf * 2, FRAME * 8)
            val r = AudioRecord.Builder()
                .setAudioFormat(format)
                .setBufferSizeInBytes(bufSize)
                .setAudioPlaybackCaptureConfig(config)
                .build()
            if (r.state != AudioRecord.STATE_INITIALIZED) {
                Log.w(TAG, "AudioRecord 초기화 실패")
                try { r.release() } catch (t: Throwable) { }
                MainActivity.dispatchYtAudioEvent("error", "")
                finishStop(false)
                return
            }
            recOpt = r
            record = r
        } catch (t: Throwable) {
            Log.w(TAG, "AudioPlaybackCapture 설정 실패: ${t.message}")
            MainActivity.dispatchYtAudioEvent("error", "")
            finishStop(false)
            return
        }
        val rec: AudioRecord = recOpt ?: return
        try {
            @Suppress("MissingPermission")
            rec.startRecording()
        } catch (t: Throwable) {
            Log.w(TAG, "startRecording 실패: ${t.message}")
            MainActivity.dispatchYtAudioEvent("error", "")
            finishStop(false)
            return
        }
        Log.i(TAG, "내부 오디오 캡처 시작 (16kHz mono PCM · lang=$langTag · silence=${silenceEndMs}ms)")
        MainActivity.dispatchYtAudioEvent("started", langTag)

        val frames = ArrayList<ShortArray>(MAX_SENTENCE_MS / 20 + 24)
        val ring = ArrayList<ShortArray>(16)
        val shorts = ShortArray(FRAME)
        var noiseDb = -60.0
        var noiseSeeded = false
        var speechFound = false
        var voicedRun = 0
        var speechStartMs = 0L
        var lastVoicedMs = 0L
        var voicedMs = 0L
        var elapsedMs = 0L
        var framesStartElapsed = 0L
        var readErrors = 0
        var everHeard = false
        var silentChecked = false
        val silenceMs = silenceEndMs.coerceIn(400, 1200).toLong()

        try {
            while (!stopRequested) {
                val n = try {
                    rec.read(shorts, 0, FRAME)
                } catch (t: Throwable) {
                    -1
                }
                if (n <= 0) {
                    if (stopRequested) break
                    readErrors++
                    if (readErrors > 50) {
                        Log.w(TAG, "읽기 실패가 계속돼서 중단")
                        break
                    }
                    Thread.sleep(20)
                    continue
                }
                readErrors = 0
                val copy = ShortArray(n)
                System.arraycopy(shorts, 0, copy, 0, n)
                val db = frameDb(copy)
                if (db > -85.0) everHeard = true

                val frameMs = n * 1000L / SAMPLE_RATE
                elapsedMs += frameMs

                /* ① 캡처 시작 뒤 10초 동안 정확히 무음(0)만 들어오면 캡처가 막힌 영상으로 본다 */
                if (!everHeard) {
                    if (!silentChecked && elapsedMs >= SILENT_CHECK_MS && playerPlaying) {
                        silentChecked = true
                        Log.w(TAG, "내부 오디오가 무음(0)만 들어옴 — 캡처 제한으로 안내")
                        MainActivity.dispatchYtAudioEvent("silent", "")
                        finishStop(false)
                        return
                    }
                    continue
                }
                silentChecked = true

                /* ② 말이 아직 시작되지 않았을 때: 소음 바닥을 따라가며 최근 300ms 를 링 버퍼에 둔다 */
                if (!speechFound) {
                    if (!noiseSeeded) {
                        noiseDb = db
                        noiseSeeded = true
                    } else if (db < noiseDb) {
                        noiseDb = noiseDb * 0.6 + db * 0.4
                    } else {
                        noiseDb = noiseDb * 0.95 + db * 0.05
                    }
                    if (noiseDb > NOISE_FLOOR_MAX_DB) noiseDb = NOISE_FLOOR_MAX_DB
                    if (noiseDb < NOISE_FLOOR_MIN_DB) noiseDb = NOISE_FLOOR_MIN_DB

                    ring.add(copy)
                    if (ring.size > 15) ring.removeAt(0)          // 20ms × 15 = 300ms 프리롤

                    val voiced = db > noiseDb + NOISE_MARGIN_DB && db > VOICED_DB
                    if (voiced) {
                        if (voicedRun == 0) speechStartMs = max(0L, elapsedMs - frameMs * 3)
                        voicedRun++
                        if (voicedRun >= 3) {
                            speechFound = true
                            voicedMs = frameMs * voicedRun
                            lastVoicedMs = elapsedMs
                            frames.clear()
                            frames.addAll(ring)
                            framesStartElapsed = max(0L, elapsedMs - (ring.size.toLong() - 1) * frameMs - frameMs)
                            Log.i(TAG, "말 시작 (noise=$noiseDb, db=$db)")
                        }
                    } else {
                        voicedRun = 0
                    }
                    continue
                }

                /* ③ 말이 시작된 뒤: 문장이 끝날 때까지 모은다 */
                frames.add(copy)
                val voiced = db > noiseDb + NOISE_MARGIN_DB && db > VOICED_DB
                if (voiced) {
                    voicedMs += frameMs
                    lastVoicedMs = elapsedMs
                }
                val quietMs = elapsedMs - lastVoicedMs
                val sentenceMs = elapsedMs - speechStartMs
                if (quietMs >= silenceMs || sentenceMs >= MAX_SENTENCE_MS) {
                    val totalMs = elapsedMs - framesStartElapsed
                    val toMs = minOf(totalMs, max(0L, lastVoicedMs - framesStartElapsed + TAIL_MS))
                    val pcm = framesToFloat(frames, toMs)
                    val voicedSnapshot = voicedMs
                    val durMs = pcm.size * 1000 / SAMPLE_RATE

                    // 상태 초기화 — 다음 문장
                    frames.clear()
                    ring.clear()
                    speechFound = false
                    voicedRun = 0
                    voicedMs = 0L
                    lastVoicedMs = 0L
                    speechStartMs = 0L
                    elapsedMs = 0L
                    framesStartElapsed = 0L

                    if (voicedSnapshot >= MIN_VOICED_MS && pcm.size >= SAMPLE_RATE / 3) {
                        Log.i(TAG, "문장 끝 (${durMs}ms, voiced=${voicedSnapshot}ms) — 즉시 멈추고 오프라인 전사")
                        MainActivity.dispatchYtAudioPauseNow()
                        transcribeExecutor.execute {
                            try {
                                val text = WhisperEngine.transcribe(pcm, langTag)
                                val clean = text.replace(Regex("\\s+"), " ").trim()
                                Log.i(TAG, "전사 결과: \"$clean\"")
                                if (clean.isNotEmpty()) MainActivity.dispatchYtAudioSentence(clean, langTag)
                            } catch (t: Throwable) {
                                Log.w(TAG, "Whisper 전사 실패: ${t.message}")
                            }
                        }
                    }
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "캡처 루프 오류: ${t.message}")
        } finally {
            try { rec.stop() } catch (t: Throwable) { }
            try { rec.release() } catch (t: Throwable) { }
            if (record === rec) record = null
            Log.i(TAG, "내부 오디오 캡처 루프 종료")
        }
    }

    private fun framesToFloat(frames: List<ShortArray>, maxMs: Long): FloatArray {
        val maxSamples = (maxMs * SAMPLE_RATE / 1000).toInt()
        val out = ArrayList<Float>(max(0, maxSamples) + 16)
        for (block in frames) {
            for (s in block) {
                if (out.size >= maxSamples) break
                out.add(s / 32768.0f)
            }
            if (out.size >= maxSamples) break
        }
        return out.toFloatArray()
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

    private fun finishStop(emitStopped: Boolean) {
        stopRequested = true
        if (!finishing.compareAndSet(false, true)) return
        running = false
        val t = captureThread
        if (t != null && t !== Thread.currentThread()) {
            try { t.join(250) } catch (e: InterruptedException) { }
        }
        captureThread = null
        try { record?.stop() } catch (t2: Throwable) { }
        try { record?.release() } catch (t3: Throwable) { }
        record = null
        try { projection?.stop() } catch (t4: Throwable) { }
        projection = null
        if (emitStopped) MainActivity.dispatchYtAudioEvent("stopped", "")
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) stopForeground(STOP_FOREGROUND_REMOVE)
            else @Suppress("DEPRECATION") stopForeground(true)
        } catch (t5: Throwable) { }
        try { stopSelf() } catch (t6: Throwable) { }
    }

    override fun onDestroy() {
        stopRequested = true
        running = false
        try { record?.stop() } catch (t: Throwable) { }
        try { record?.release() } catch (t2: Throwable) { }
        record = null
        try { projection?.stop() } catch (t3: Throwable) { }
        projection = null
        try { transcribeExecutor.shutdownNow() } catch (t4: Throwable) { }
        Log.i(TAG, "YoutubeAudioCaptureService 종료")
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
