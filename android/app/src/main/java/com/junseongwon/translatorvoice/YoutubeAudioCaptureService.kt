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
import android.graphics.Bitmap
import android.graphics.PixelFormat
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.Image
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.SystemClock
import android.util.Base64
import android.util.DisplayMetrics
import android.util.Log
import android.view.WindowManager
import com.google.android.gms.tasks.Tasks
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.Text as MlText
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.TextRecognizer
import com.google.mlkit.vision.text.chinese.ChineseTextRecognizerOptions
import com.google.mlkit.vision.text.japanese.JapaneseTextRecognizerOptions
import com.google.mlkit.vision.text.korean.KoreanTextRecognizerOptions
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicInteger
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sqrt

/**
 * v232/v236 🎧 🎓 유튜브 학습 — 노스피커(이어폰 낀 채로도 OK) 내부 오디오 캡처 + (개인 Gemini 키가 있으면 Gemini 2.5 Flash · 없으면 오프라인 Whisper 0원).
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
        const val EXTRA_TO_LANG = "yt_to_lang"
        const val EXTRA_GEM_KEY = "yt_gem_key"

        const val SAMPLE_RATE = 16000
        /** v236: 개인 Gemini 키가 있을 때 Gemini 2.5 Flash 오디오 전사·번역 1회 호출 제한 시간 */
        private const val GEMINI_TOTAL_TIMEOUT_MS = 20_000L
        private const val GEMINI_MODEL = "gemini-2.5-flash"
        /**
         * v249: Gemini HTTP 제한 시간. 예전 connect 12초 + read 22초 = 최대 34초가 전체 watchdog(20초)보다 길어
         *  응답이 오기 전에 '빈 전사'로 먼저 실패 처리됐다. 합(6+12=18초)이 watchdog 안에 들어오도록 맞춘다.
         */
        private const val GEMINI_CONNECT_TIMEOUT_MS = 6_000
        private const val GEMINI_READ_TIMEOUT_MS = 12_000
        /** v249: 전사 실패 이유 코드 — JS 상태 줄에 「소리는 들었는데 문장을 못 알아들었어요 · 빈 전사(E14)」처럼 보인다 */
        const val FAIL_EMPTY = "E14"       // 소리는 들었지만 전사 결과가 비어 있음 (Whisper 필터·무음 판정)
        const val FAIL_TIMEOUT = "E15"     // 전사 제한 시간(20초) 초과
        const val FAIL_MODEL = "E16"       // 오프라인 Whisper 모델을 아직 열지 못함

        // ---- v255 🎓 유튜브 학습 — 무자막 영상 화면 속 자막(하드 자막) OCR ----
        /** 화면 프레임 캡처(OCR) 주기 — 500~700ms 스로틀링 */
        const val OCR_INTERVAL_MS = 600L
        /** 같은 자막이 이만큼 그대로 보이면 문장이 끝난 것(무변화 구간)으로 본다 */
        const val OCR_STABLE_SENTENCE_MS = 1800L
        /** 문장부호(. ? !)가 있는 자막은 한 번 더 읽히면 문장 끝으로 본다 */
        const val OCR_PUNCT_STABLE_MS = 500L
        /** 자막이 바뀌었을 때 이전 자막이 이만큼 보였으면 그 문장이 끝난 것으로 본다 */
        const val OCR_MIN_HOLD_MS = 600L
        /** 같은 자막 문장 중복 표시 방지(연속 동일 텍스트 중복 제거) */
        const val OCR_DEDUPE_MS = 8000L
        /** OCR 가 자막 문장을 표시한 직후 같은 문장을 오디오 Whisper 로 또 전사하지 않는 시간 */
        const val OCR_AUDIO_SUPPRESS_MS = 10000L

        /** v255: 화면 자막 OCR 켜짐 여부 — 무자막 영상일 때 JS 가 true, 자막 트랙(CC)이 있으면 false */
        @Volatile var ocrEnabled: Boolean = true
        /** v255: OCR 자막 언어 힌트 (auto · ko · en · ja · zh …) */
        @Volatile var ocrLangHint: String = "auto"

        fun setOcrEnabled(enabled: Boolean, lang: String?) {
            ocrEnabled = enabled
            if (!lang.isNullOrBlank()) ocrLangHint = lang.trim()
            Log.i(TAG, "v255 화면 자막 OCR ${if (enabled) "ON" else "OFF"} · lang=$ocrLangHint")
        }

        /** v236: 캡처 중에도 바뀔 수 있는 영상 언어(src) · 번역 언어(to) · 개인 Gemini API 키 */
        @Volatile var liveLangTag: String = "auto"
        @Volatile var liveToLang: String = ""
        @Volatile var liveGemKey: String = ""

        /** v241: 캡처 시작 실패 원인 코드 — 마지막 start() 실패 코드 (svc-start:ForegroundServiceStartNotAllowedException 등) */
        @Volatile var lastStartCode: String = ""

        /** v241: 실패 코드에 예외 클래스 이름을 붙인다 (예: "fgs-perm:SecurityException") — JS 상태 배지에 「· E1」로 보인다 */
        fun codeOf(base: String, t: Throwable? = null): String {
            if (t == null) return base
            val n = t.javaClass.simpleName.take(28)
            return if (n.isEmpty()) base else base + ":" + n
        }
        fun setOptions(srcLang: String?, toLang: String?, gemKey: String?) {
            try {
                if (!srcLang.isNullOrBlank()) liveLangTag = srcLang.trim()
                if (toLang != null) liveToLang = toLang.trim()
                if (gemKey != null) liveGemKey = gemKey.trim()
            } catch (t: Throwable) { }
        }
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

        fun start(ctx: Context, resultCode: Int, data: Intent, lang: String, toLang: String = "", gemKey: String = ""): Boolean {
            lastStartCode = ""
            return try {
                liveLangTag = lang.ifBlank { "auto" }
                liveToLang = toLang
                liveGemKey = gemKey
                val i = Intent(ctx, YoutubeAudioCaptureService::class.java).apply {
                    action = ACTION_START
                    putExtra(EXTRA_RESULT_CODE, resultCode)
                    putExtra(EXTRA_RESULT_DATA, data)
                    putExtra(EXTRA_LANG, lang)
                    putExtra(EXTRA_TO_LANG, toLang)
                    putExtra(EXTRA_GEM_KEY, gemKey)
                }
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) ctx.startForegroundService(i)
                else ctx.startService(i)
                true
            } catch (e: Exception) {
                // v241: Android 12+ ForegroundServiceStartNotAllowedException 등 — 원인 코드를 남긴다
                lastStartCode = codeOf("svc-start", e)
                Log.w(TAG, "v241 start 실패($lastStartCode): ${e.message}")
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
    private val sentenceSeq = AtomicInteger(0)
    private val pendingReq = AtomicInteger(0)
    private val watchdogHandler = Handler(Looper.getMainLooper())

    // v255 🎓 무자막 영상 화면 속 자막(하드 자막) OCR — MediaProjection VirtualDisplay + ImageReader + ML Kit TextRecognition
    private var ocrVirtualDisplay: VirtualDisplay? = null
    private var ocrReader: ImageReader? = null
    private var ocrThread: Thread? = null
    private var ocrRecognizer: TextRecognizer? = null
    private var ocrRecognizerKey: String = ""
    @Volatile private var ocrLastDispatchAt: Long = 0L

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
        liveLangTag = (intent?.getStringExtra(EXTRA_LANG) ?: "auto").ifBlank { "auto" }
        liveToLang = intent?.getStringExtra(EXTRA_TO_LANG) ?: ""
        val keyExtra = intent?.getStringExtra(EXTRA_GEM_KEY) ?: ""
        if (keyExtra.isNotBlank()) liveGemKey = keyExtra.trim()
        if (resultCode == 0 || data == null) {
            Log.w(TAG, "MediaProjection 결과가 없음 (권한 거절)")
            MainActivity.dispatchYtAudioEvent("denied", "")
            stopSelf()
            return START_NOT_STICKY
        }
        createChannel()
        /* v241: startForeground 실패는 원인 코드(fgs-perm / fgs-other)로 알린다 — Android 14+ 는 mediaProjection FGS 권한 검사를 한다 */
        val fgsCode = startForegroundCompat()
        if (fgsCode != null) {
            Log.w(TAG, "v241 startForeground 실패 코드=$fgsCode")
            MainActivity.dispatchYtAudioEvent("error", fgsCode)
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
                Log.w(TAG, "v241 MediaProjection 이 null")
                MainActivity.dispatchYtAudioEvent("error", "mp-null")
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
            startScreenOcr(mp)
        } catch (t: Throwable) {
            val c = codeOf("mp-exc", t)
            Log.w(TAG, "v241 MediaProjection 시작 실패($c): ${t.message}")
            MainActivity.dispatchYtAudioEvent("error", c)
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

    /** v241: 성공이면 null, 실패면 원인 코드(fgs-perm / fgs-other)를 돌려준다 */
    private fun startForegroundCompat(): String? {
        val n = buildNotification()
        var firstCode: String? = null
        if (Build.VERSION.SDK_INT >= 29) {
            try {
                startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
                return null
            } catch (e: SecurityException) {
                firstCode = codeOf("fgs-perm", e)
                Log.w(TAG, "v241 startForeground mediaProjection 권한 실패($firstCode): ${e.message}")
            } catch (e: Exception) {
                firstCode = codeOf("fgs-other", e)
                Log.w(TAG, "v241 startForeground mediaProjection($firstCode): ${e.message}")
            }
        }
        return try {
            startForeground(NOTIF_ID, n)
            null
        } catch (e: SecurityException) {
            val c = codeOf("fgs-perm", e)
            Log.w(TAG, "v241 startForeground 폴백 권한 실패($c): ${e.message}")
            firstCode ?: c
        } catch (e: Exception) {
            val c = codeOf("fgs-other", e)
            Log.w(TAG, "v241 startForeground 폴백 실패($c): ${e.message}")
            firstCode ?: c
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
            /* v241: 최소 버퍼가 0/음수로 오는 기기도 있다 — 400ms(FRAME×2×20바이트 × 20프레임) 여유를 둬 오버런을 막는다 */
            val bufSize = max(if (minBuf > 0) minBuf * 4 else 0, FRAME * 2 * 20)
            val r = AudioRecord.Builder()
                .setAudioFormat(format)
                .setBufferSizeInBytes(bufSize)
                .setAudioPlaybackCaptureConfig(config)
                .build()
            if (r.state != AudioRecord.STATE_INITIALIZED) {
                Log.w(TAG, "v241 AudioRecord 초기화 실패 (state=${r.state})")
                try { r.release() } catch (t: Throwable) { }
                MainActivity.dispatchYtAudioEvent("error", "ar-init")
                finishStop(false)
                return
            }
            recOpt = r
            record = r
        } catch (t: Throwable) {
            val c = codeOf("ar-exc", t)
            Log.w(TAG, "v241 AudioPlaybackCapture 설정 실패($c): ${t.message}")
            MainActivity.dispatchYtAudioEvent("error", c)
            finishStop(false)
            return
        }
        val rec: AudioRecord = recOpt ?: return
        try {
            @Suppress("MissingPermission")
            rec.startRecording()
        } catch (t: Throwable) {
            val c = codeOf("rec-exc", t)
            Log.w(TAG, "v241 startRecording 실패($c): ${t.message}")
            MainActivity.dispatchYtAudioEvent("error", c)
            finishStop(false)
            return
        }
        Log.i(TAG, "내부 오디오 캡처 시작 (16kHz mono PCM · lang=$liveLangTag · to=$liveToLang · gemini=${effectiveGeminiKey().isNotEmpty()} · silence=${silenceEndMs}ms)")
        MainActivity.dispatchYtAudioEvent("started", liveLangTag)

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
                    /* v249: 내부 오디오 캡처는 영상 음량이 작으면 PCM 이 아주 작게 들어와 Whisper 가 빈 값을 돌려줬다 → 전사 전에 음량을 키운다 */
                    val pcm = normalizePcm(framesToFloat(frames, toMs))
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

                    if (voicedSnapshot >= MIN_VOICED_MS && pcm.size >= SAMPLE_RATE / 3 && ocrEnabled && (SystemClock.elapsedRealtime() - ocrLastDispatchAt) < OCR_AUDIO_SUPPRESS_MS) {
                        /* v255: 화면 자막 OCR 가 방금 같은 문장을 표시했다 — 같은 말을 오디오 Whisper 로 또 전사하지 않는다 */
                        Log.i(TAG, "v255 OCR 자막 표시 직후 — 같은 문장 오디오 전사 생략")
                    } else if (voicedSnapshot >= MIN_VOICED_MS && pcm.size >= SAMPLE_RATE / 3) {
                        val srcSnap = liveLangTag
                        val toSnap = liveToLang
                        val keySnap = effectiveGeminiKey()
                        Log.i(TAG, "문장 끝 (${durMs}ms, voiced=${voicedSnapshot}ms) — 즉시 멈추고 전사(${if (keySnap.isNotEmpty()) "개인 Gemini 키 → Gemini 2.5 Flash" else "오프라인 Whisper 0원"})")
                        MainActivity.dispatchYtAudioPauseNow()
                        val reqId = sentenceSeq.incrementAndGet()
                        pendingReq.set(reqId)
                        val timeoutTask = Runnable {
                            if (pendingReq.compareAndSet(reqId, 0)) {
                                Log.w(TAG, "v249 전사 타임아웃 (${GEMINI_TOTAL_TIMEOUT_MS}ms) — '번역 중' 오버레이 닫고 E15 알림")
                                MainActivity.dispatchYtAudioFail(srcSnap, FAIL_TIMEOUT)
                            }
                        }
                        watchdogHandler.postDelayed(timeoutTask, GEMINI_TOTAL_TIMEOUT_MS)
                        transcribeExecutor.execute {
                            var clean = ""
                            var translated = ""
                            var wordsJson = ""
                            var gemErr = ""
                            try {
                                if (keySnap.isNotEmpty()) {
                                    // ① 개인 Gemini API 키(유저 본인 무료 쿼터 · 개발자 비용 0원) → Gemini 2.5 Flash 로 원문 받아쓰기 + 핵심 단어 뜻 + 번역 1회 호출
                                    try {
                                        val wav = wavFromPcm16(pcm16FromFloats(pcm))
                                        val g = geminiTranscribe(keySnap, wav, srcSnap, toSnap)
                                        clean = g.first.replace(Regex("\\s+"), " ").trim()
                                        translated = g.second.replace(Regex("\\s+"), " ").trim()
                                        wordsJson = g.third
                                        Log.i(TAG, "Gemini 2.5 Flash 전사 성공 (원문 ${clean.length}자 · 번역 ${translated.length}자 · 단어 ${wordsJson.length}자)")
                                    } catch (t: Throwable) {
                                        gemErr = (t.message ?: t.javaClass.simpleName)
                                        Log.w(TAG, "Gemini 전사 실패 → 오프라인 Whisper 폴백: ${t.message}")
                                        clean = ""
                                        translated = ""
                                        wordsJson = ""
                                    }
                                }
                                if (clean.isEmpty()) {
                                    // ② 키가 없거나 Gemini 실패 → 오프라인 WhisperEngine(whisper.cpp · 기기 안 · 0원) 폴백 (단어 뜻 줄 없음)
                                    val text = WhisperEngine.transcribe(pcm, srcSnap)
                                    clean = text.replace(Regex("\\s+"), " ").trim()
                                    translated = ""
                                    wordsJson = ""
                                    Log.i(TAG, "Whisper 전사 결과: \"$clean\"")
                                }
                            } catch (t: Throwable) {
                                Log.w(TAG, "전사 실패: ${t.message}")
                                clean = ""
                                translated = ""
                                wordsJson = ""
                            }
                            watchdogHandler.removeCallbacks(timeoutTask)
                            val still = pendingReq.compareAndSet(reqId, 0)
                            if (clean.isNotEmpty()) {
                                // v236: 전사·번역이 끝났으면 '번역 중' 오버레이를 닫고 원문·단어 뜻·번역을 보낸다 (타임아웃 뒤 늦게 끝나도 결과가 있으면 보여 준다)
                                if (still || pendingReq.get() == 0) MainActivity.dispatchYtAudioSentence(clean, srcSnap, translated, wordsJson)
                            } else if (still) {
                                // v249: 빈 값·오류 — 반드시 오버레이를 닫고 이유 코드(E14 빈 전사 · E16 모델 준비 안 됨)를 붙여 알린다
                                val ready = try { WhisperEngine.isReady() } catch (t: Throwable) { false }
                                val failCode = if (keySnap.isEmpty() && !ready) FAIL_MODEL else FAIL_EMPTY
                                Log.w(TAG, "v249 빈 전사($failCode) — whisperReady=$ready · geminiKey=${keySnap.isNotEmpty()} · dur=${durMs}ms · voiced=${voicedSnapshot}ms · gem=$gemErr")
                                MainActivity.dispatchYtAudioFail(srcSnap, failCode)
                            }
                        }
                    }
                }
            }
        } catch (t: Throwable) {
            val c = codeOf("cap-exc", t)
            Log.w(TAG, "v241 캡처 루프 오류($c): ${t.message}")
            if (!stopRequested && !finishing.get()) {
                MainActivity.dispatchYtAudioEvent("error", c)
                finishStop(false)
            }
        } finally {
            try { rec.stop() } catch (t: Throwable) { }
            try { rec.release() } catch (t: Throwable) { }
            if (record === rec) record = null
            Log.i(TAG, "내부 오디오 캡처 루프 종료")
        }
    }

    /* ---- v236: 개인 Gemini 키(기기에 저장된 gemini_key_v1 · ai_key_gemini 포함) · 오디오 WAV · Gemini 2.5 Flash 전사+번역 ---- */
    private fun effectiveGeminiKey(): String {
        val k = liveGemKey.trim()
        if (k.isNotEmpty()) return k
        return try {
            val sp = getSharedPreferences("jb_ai_prefs", Context.MODE_PRIVATE)
            (sp.getString("gemini_key_v1", "") ?: "").trim().ifBlank { (sp.getString("ai_key_gemini", "") ?: "").trim() }
        } catch (t: Throwable) { "" }
    }

    private fun normLang(lang: String): String {
        val l = lang.trim().lowercase()
        if (l.isEmpty() || l == "auto") return "auto"
        return l.split('-', '_')[0].ifBlank { "auto" }
    }

    private fun langLabel(code: String): String = when (code.trim().lowercase()) {
        "ko" -> "Korean"; "en" -> "English"; "ja" -> "Japanese"; "zh" -> "Chinese"; "th" -> "Thai"
        "vi" -> "Vietnamese"; "es" -> "Spanish"; "fr" -> "French"; "de" -> "German"; "ru" -> "Russian"
        "id" -> "Indonesian"; "pt" -> "Portuguese"; "it" -> "Italian"; "ar" -> "Arabic"; "hi" -> "Hindi"
        else -> code
    }

    private fun pcm16FromFloats(pcm: FloatArray): ByteArray {
        val out = ByteArray(pcm.size * 2)
        for (i in pcm.indices) {
            val v = (pcm[i] * 32767f).toInt().coerceIn(-32768, 32767)
            out[i * 2] = (v and 0xFF).toByte()
            out[i * 2 + 1] = ((v shr 8) and 0xFF).toByte()
        }
        return out
    }

    private fun wavFromPcm16(pcm: ByteArray): ByteArray {
        val total = 44 + pcm.size
        val bb = ByteBuffer.allocate(total).order(ByteOrder.LITTLE_ENDIAN)
        bb.put("RIFF".toByteArray(Charsets.US_ASCII)); bb.putInt(36 + pcm.size); bb.put("WAVE".toByteArray(Charsets.US_ASCII))
        bb.put("fmt ".toByteArray(Charsets.US_ASCII)); bb.putInt(16)
        bb.putShort(1.toShort()); bb.putShort(1.toShort()); bb.putInt(SAMPLE_RATE)
        bb.putInt(SAMPLE_RATE * 2); bb.putShort(2.toShort()); bb.putShort(16.toShort())
        bb.put("data".toByteArray(Charsets.US_ASCII)); bb.putInt(pcm.size); bb.put(pcm)
        return bb.array()
    }

    /** 16kHz mono PCM16(WAV) → Gemini 2.5 Flash generateContent(inlineData audio/wav) 로 원문·핵심 단어 뜻·번역을 한 번에
     *  @return Triple(원문, 전체 번역, 단어 뜻 JSON 문자열 [{"w":"원문단어","g":"도착어뜻"}, ...]) */
    private fun geminiTranscribe(key: String, wav: ByteArray, srcLang: String, toLang: String): Triple<String, String, String> {
        val b64 = Base64.encodeToString(wav, Base64.NO_WRAP)
        val src = normLang(srcLang)
        val to = normLang(toLang)
        val doTranslate = to != "auto" && to.isNotEmpty() && to != src
        val prompt = StringBuilder()
            .append("You are a precise subtitle transcriber and translator for a language-learning app.\n")
            .append("Listen carefully to this short audio clip from a video (it may contain background music, noise or movie dialogue).\n")
            .append("1) Transcribe exactly what is said in the original language")
            .apply { if (src != "auto") append(" (language code: $src)") else append(" (detect the original language)") }
            .append(".\n").apply {
                if (doTranslate) append("2) Translate the transcript naturally and accurately into ${langLabel(to)} (language code: $to).\n")
            }
            .append("3) Pick 4 to 8 key words or short phrases from the original transcript that a learner should know, and give each one a short meaning in ${langLabel(to)}.\n")
            .append("Respond with ONLY one compact JSON object, no markdown, no code fence:\n")
            .append("{\"text\":\"<original transcript>\",\"translation\":\"<full translation>\",\"words\":[{\"w\":\"<original word or phrase>\",\"g\":\"<meaning in ${langLabel(to)}>\"}]}\n")
            .append("If the audio has no clear speech, respond exactly: {\"text\":\"\",\"translation\":\"\",\"words\":[]}\n")
            .append("Do not add notes or explanations.").toString()
        val parts = JSONArray()
        parts.put(JSONObject().put("text", prompt))
        parts.put(JSONObject().put("inlineData", JSONObject().put("mimeType", "audio/wav").put("data", b64)))
        val body = JSONObject()
            .put("contents", JSONArray().put(JSONObject().put("parts", parts)))
            .put("generationConfig", JSONObject().put("temperature", 0).put("thinkingConfig", JSONObject().put("thinkingBudget", 0)))
            .toString()
        val resp = geminiRequest(GEMINI_MODEL, key, body)
        val parsed = parseGeminiJson(resp)
        val text = parsed.first.replace(Regex("\\s+"), " ").trim()
        val tr = if (doTranslate) parsed.second.replace(Regex("\\s+"), " ").trim() else ""
        val words = if (doTranslate) parsed.third else ""
        return Triple(text, tr, words)
    }

    private fun geminiRequest(model: String, key: String, bodyJson: String): String {
        val url = URL("https://generativelanguage.googleapis.com/v1beta/models/$model:generateContent?key=" + URLEncoder.encode(key, "UTF-8"))
        val conn = url.openConnection() as HttpURLConnection
        try {
            conn.requestMethod = "POST"
            conn.connectTimeout = GEMINI_CONNECT_TIMEOUT_MS
            conn.readTimeout = GEMINI_READ_TIMEOUT_MS
            conn.doOutput = true
            conn.setRequestProperty("Content-Type", "application/json; charset=utf-8")
            conn.outputStream.use { it.write(bodyJson.toByteArray(Charsets.UTF_8)) }
            val code = conn.responseCode
            val stream = if (code in 200..299) conn.inputStream else (conn.errorStream ?: conn.inputStream)
            val raw = stream.use { it.readBytes().toString(Charsets.UTF_8) }
            if (code !in 200..299) throw IllegalStateException("HTTP $code: ${raw.take(180)}")
            val root = JSONObject(raw)
            val cands = root.optJSONArray("candidates") ?: throw IllegalStateException("no candidates")
            val c0 = cands.optJSONObject(0) ?: throw IllegalStateException("no candidate")
            val parts = c0.optJSONObject("content")?.optJSONArray("parts") ?: throw IllegalStateException("no parts")
            val sb = StringBuilder()
            for (i in 0 until parts.length()) {
                val tx = parts.optJSONObject(i)?.optString("text", "") ?: ""
                if (tx.isNotEmpty()) sb.append(tx)
            }
            val out = sb.toString().trim()
            if (out.isEmpty()) throw IllegalStateException("empty response")
            return out
        } finally {
            try { conn.disconnect() } catch (t: Throwable) { }
        }
    }

    private fun parseGeminiJson(raw: String): Triple<String, String, String> {
        var t = raw.trim()
        if (t.startsWith("```")) {
            t = t.removePrefix("```json").removePrefix("```JSON").removePrefix("```").trim()
            val end = t.lastIndexOf("```")
            if (end >= 0) t = t.substring(0, end).trim()
        }
        val a = t.indexOf('{'); val b = t.lastIndexOf('}')
        if (a >= 0 && b > a) t = t.substring(a, b + 1)
        return try {
            val o = JSONObject(t)
            val text = o.optString("text", "")
            val tr = o.optString("translation", "")
            // 핵심 단어 목록 — 최대 8개 · 원문단어 w 와 도착어 뜻 g 가 둘 다 있는 것만
            val wordsIn = o.optJSONArray("words")
            val clean = JSONArray()
            if (wordsIn != null) {
                for (i in 0 until minOf(wordsIn.length(), 12)) {
                    val it = wordsIn.optJSONObject(i) ?: continue
                    val w = it.optString("w", "").trim()
                    val g = it.optString("g", "").ifBlank { it.optString("meaning", "") }.trim()
                    if (w.isNotEmpty() && g.isNotEmpty()) {
                        clean.put(JSONObject().put("w", w).put("g", g))
                        if (clean.length() >= 8) break
                    }
                }
            }
            Triple(text, tr, if (clean.length() > 0) clean.toString() else "")
        } catch (t2: Throwable) {
            // JSON 이 아니면 원문 텍스트만이라도 살린다 (번역은 JS 가 다시 시도)
            Triple(t.replace(Regex("^[\\s\"']+|[\\s\"']+$"), ""), "", "")
        }
    }

    /**
     * v249: 조용한 캡처 음량 정규화 — peak 가 0.5 미만이면 0.85 가 되도록 키운다 (최대 24배 = +27.6dB · 클리핑 방지).
     *  내부 오디오 캡처(AudioPlaybackCapture)는 영상 음량이 작으면 PCM 이 0.01~0.1 수준으로 들어와 Whisper 가 말을 못 알아듣고
     *  빈 문자열을 돌려줬다. peak 가 이미 0.5 이상이면 그대로 둔다.
     */
    private fun normalizePcm(pcm: FloatArray): FloatArray {
        var peak = 0f
        for (i in pcm.indices) {
            val a = if (pcm[i] < 0f) -pcm[i] else pcm[i]
            if (a > peak) peak = a
        }
        if (peak <= 0.0001f || peak >= 0.5f) return pcm
        val gain = minOf(0.85f / peak, 24f)
        val out = FloatArray(pcm.size)
        for (i in pcm.indices) {
            val v = pcm[i] * gain
            out[i] = when {
                v > 1f -> 1f
                v < -1f -> -1f
                else -> v
            }
        }
        Log.i(TAG, "v249 조용한 캡처 음량 정규화 peak=%.3f → %.2fx (%dms)".format(peak, gain, pcm.size * 1000 / SAMPLE_RATE))
        return out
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

    /* ==== v255 🎓 유튜브 학습 — 무자막 영상 화면 속 자막(하드 자막) OCR ====
       · 이미 허용된 MediaProjection 세션에 VirtualDisplay + ImageReader(600ms 주기 스로틀링) 를 만들고
         화면 하단 자막 영역 중심(가로 6~94% · 세로 62~97%)을 크롭해 ML Kit TextRecognition 으로 읽는다
       · 연속 동일 텍스트 중복 제거 · 문장부호(. ? !) · 자막 전환 · 무변화 구간(1.8초) 이면 문장 끝으로 보고
         영상을 일시정지(dispatchYtAudioPauseNow) + 원문·번역 표시(dispatchYtAudioOcr → 기존 번역 경로) */
    private fun startScreenOcr(mp: MediaProjection) {
        if (ocrReader != null) return
        try {
            val wm = getSystemService(Context.WINDOW_SERVICE) as WindowManager
            val dm = DisplayMetrics()
            @Suppress("DEPRECATION")
            wm.defaultDisplay.getRealMetrics(dm)
            val realW = dm.widthPixels.coerceAtLeast(1)
            val realH = dm.heightPixels.coerceAtLeast(1)
            val scale = if (realW > 1080) 1080f / realW else 1f
            val w = (realW * scale).toInt().coerceAtLeast(1)
            val h = (realH * scale).toInt().coerceAtLeast(1)
            val reader = ImageReader.newInstance(w, h, PixelFormat.RGBA_8888, 2)
            val vd = mp.createVirtualDisplay(
                "JuneBeeYtSubtitleOcr", w, h, dm.densityDpi,
                DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, reader.surface, null, null
            )
            if (vd == null) {
                try { reader.close() } catch (t: Throwable) { }
                Log.w(TAG, "v255 VirtualDisplay 가 null — 화면 자막 OCR 생략")
                return
            }
            ocrReader = reader
            ocrVirtualDisplay = vd
            ocrThread = Thread({ runScreenOcr(reader, w, h) }, "yt-screen-ocr").also { it.start() }
            Log.i(TAG, "v255 화면 자막 OCR 시작 (${w}x${h} · ${OCR_INTERVAL_MS}ms 주기 · ML Kit TextRecognition)")
        } catch (t: Throwable) {
            Log.w(TAG, "v255 화면 자막 OCR 시작 실패: ${t.message}")
            stopScreenOcr()
        }
    }

    private fun stopScreenOcr() {
        try { ocrThread?.interrupt() } catch (t0: Throwable) { }
        try { ocrVirtualDisplay?.release() } catch (t1: Throwable) { }
        ocrVirtualDisplay = null
        try { ocrReader?.close() } catch (t2: Throwable) { }
        ocrReader = null
        try { ocrRecognizer?.close() } catch (t3: Throwable) { }
        ocrRecognizer = null
        ocrRecognizerKey = ""
        ocrThread = null
    }

    private fun runScreenOcr(reader: ImageReader, w: Int, h: Int) {
        var prevText = ""
        var prevSince = 0L
        var lastDispatched = ""
        var lastDispatchedAt = 0L
        var emptyCount = 0
        var lastRunAt = 0L
        while (!stopRequested) {
            try {
                if (!ocrEnabled) {
                    try { reader.acquireLatestImage()?.close() } catch (t0: Throwable) { }
                    try { Thread.sleep(200) } catch (ie: InterruptedException) { break }
                    continue
                }
                val img: Image? = try { reader.acquireLatestImage() } catch (t1: Throwable) { null }
                if (img == null) {
                    try { Thread.sleep(120) } catch (ie2: InterruptedException) { break }
                    continue
                }
                val now = SystemClock.elapsedRealtime()
                if (now - lastRunAt < OCR_INTERVAL_MS) {
                    try { img.close() } catch (t2: Throwable) { }
                    try { Thread.sleep(80) } catch (ie3: InterruptedException) { break }
                    continue
                }
                lastRunAt = now
                val crop = try {
                    imageToSubtitleCrop(img, w, h)
                } catch (t3: Throwable) {
                    null
                } finally {
                    try { img.close() } catch (t4: Throwable) { }
                }
                if (crop == null) continue
                val raw: String? = try {
                    ocrBitmap(crop)
                } catch (t5: Throwable) {
                    if (!stopRequested) Log.w(TAG, "v255 OCR 실패: ${t5.message}")
                    null
                } finally {
                    try { crop.recycle() } catch (t6: Throwable) { }
                }
                if (raw == null || stopRequested) continue
                val txt = cleanOcrText(raw)
                val tNow = SystemClock.elapsedRealtime()
                if (txt.isEmpty() || isOcrNoise(txt)) {
                    emptyCount++
                    if (emptyCount >= 2 && prevText.isNotEmpty()) {
                        val held = tNow - prevSince
                        val dup = prevText == lastDispatched && (tNow - lastDispatchedAt) < OCR_DEDUPE_MS
                        if (!dup && held >= OCR_MIN_HOLD_MS) {
                            lastDispatched = prevText
                            lastDispatchedAt = tNow
                            dispatchOcrSentence(prevText)
                        }
                        prevText = ""
                    }
                    continue
                }
                emptyCount = 0
                if (txt == prevText) {
                    val stable = tNow - prevSince
                    val dup = txt == lastDispatched && (tNow - lastDispatchedAt) < OCR_DEDUPE_MS
                    if (!dup) {
                        val punct = endsWithSentencePunct(txt)
                        if ((punct && stable >= OCR_PUNCT_STABLE_MS) || stable >= OCR_STABLE_SENTENCE_MS) {
                            lastDispatched = txt
                            lastDispatchedAt = tNow
                            dispatchOcrSentence(txt)
                        }
                    }
                } else {
                    /* 자막 전환 — 이전 자막이 충분히 보였다면 그 문장이 끝난 것으로 보고 표시 */
                    if (prevText.isNotEmpty()) {
                        val held = tNow - prevSince
                        val dup = prevText == lastDispatched && (tNow - lastDispatchedAt) < OCR_DEDUPE_MS
                        if (!dup && held >= OCR_MIN_HOLD_MS && !isOcrNoise(prevText)) {
                            lastDispatched = prevText
                            lastDispatchedAt = tNow
                            dispatchOcrSentence(prevText)
                        }
                    }
                    prevText = txt
                    prevSince = tNow
                }
            } catch (t: Throwable) {
                if (stopRequested) break
                Log.w(TAG, "v255 화면 자막 OCR 루프 오류: ${t.message}")
                try { Thread.sleep(300) } catch (ie: InterruptedException) { break }
            }
        }
        Log.i(TAG, "v255 화면 자막 OCR 루프 종료")
    }

    private fun dispatchOcrSentence(txt: String) {
        ocrLastDispatchAt = SystemClock.elapsedRealtime()
        Log.i(TAG, "v255 OCR 자막 문장 끝 → 영상 일시정지 + 번역 전달: \"$txt\"")
        MainActivity.dispatchYtAudioPauseNow()
        MainActivity.dispatchYtAudioOcr(txt, ocrLangHint)
    }

    private fun imageToSubtitleCrop(img: Image, w: Int, h: Int): Bitmap? {
        val iw = (if (img.width > 0) img.width else w).coerceAtLeast(1)
        val ih = (if (img.height > 0) img.height else h).coerceAtLeast(1)
        val plane = img.planes[0]
        val buffer = plane.buffer
        try { buffer.rewind() } catch (t0: Throwable) { }
        val pixelStride = plane.pixelStride.coerceAtLeast(1)
        val rowStride = plane.rowStride
        val rowPadding = rowStride - pixelStride * iw
        val bmpW = iw + rowPadding / pixelStride
        val full = Bitmap.createBitmap(bmpW, ih, Bitmap.Config.ARGB_8888)
        full.copyPixelsFromBuffer(buffer)
        /* 영상 하단 자막 영역 중심 크롭 — 가로 6~94% · 세로 62~97% */
        val x0 = (iw * 0.06f).toInt().coerceIn(0, iw - 1)
        val x1 = (iw * 0.94f).toInt().coerceIn(x0 + 1, iw)
        val y0 = (ih * 0.62f).toInt().coerceIn(0, ih - 1)
        val y1 = (ih * 0.97f).toInt().coerceIn(y0 + 1, ih)
        val crop = Bitmap.createBitmap(full, x0, y0, x1 - x0, y1 - y0)
        if (crop !== full) {
            try { full.recycle() } catch (t1: Throwable) { }
        }
        return crop
    }

    @Synchronized
    private fun recognizerFor(lang: String): TextRecognizer {
        val key = when {
            lang.startsWith("ko", true) -> "ko"
            lang.startsWith("ja", true) -> "ja"
            lang.startsWith("zh", true) || lang.startsWith("cn", true) -> "zh"
            else -> "lat"
        }
        val cur = ocrRecognizer
        if (cur != null && ocrRecognizerKey == key) return cur
        try { cur?.close() } catch (t0: Throwable) { }
        val client = when (key) {
            "ko" -> TextRecognition.getClient(KoreanTextRecognizerOptions.Builder().build())
            "ja" -> TextRecognition.getClient(JapaneseTextRecognizerOptions.Builder().build())
            "zh" -> TextRecognition.getClient(ChineseTextRecognizerOptions.Builder().build())
            else -> TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
        }
        ocrRecognizer = client
        ocrRecognizerKey = key
        Log.i(TAG, "v255 OCR 인식기 준비 key=$key (lang=$lang)")
        return client
    }

    private fun ocrBitmap(bmp: Bitmap): String {
        val lang = ocrLangHint.ifBlank { liveLangTag }
        val rec = recognizerFor(lang)
        val input = InputImage.fromBitmap(bmp, 0)
        val result: MlText = Tasks.await(rec.process(input), 4, TimeUnit.SECONDS)
        return textFromOcr(result)
    }

    private fun textFromOcr(result: MlText): String {
        val sb = StringBuilder()
        for (block in result.textBlocks) {
            for (line in block.lines) {
                val t = line.text.trim()
                if (t.isEmpty()) continue
                if (sb.isNotEmpty()) sb.append(' ')
                sb.append(t)
            }
        }
        return sb.toString()
    }

    private fun cleanOcrText(raw: String): String {
        var s = raw.replace('\n', ' ').replace(Regex("\\s+"), " ").trim()
        s = s.replace(Regex("^[|\\[\\]{}<>~*•·]+|[|\\[\\]{}<>~*•·]+$"), "").trim()
        return s
    }

    private fun isOcrNoise(t: String): Boolean {
        var letters = 0
        for (c in t) if (c.isLetterOrDigit()) letters++
        return letters < 2
    }

    private fun endsWithSentencePunct(t: String): Boolean {
        val s = t.trimEnd()
        if (s.isEmpty()) return false
        return when (s.last()) {
            '.', '?', '!', '。', '？', '！' -> true
            else -> false
        }
    }

    private fun finishStop(emitStopped: Boolean) {
        stopRequested = true
        if (!finishing.compareAndSet(false, true)) return
        running = false
        try { watchdogHandler.removeCallbacksAndMessages(null) } catch (t0: Throwable) { }
        pendingReq.set(0)
        val t = captureThread
        if (t != null && t !== Thread.currentThread()) {
            try { t.join(250) } catch (e: InterruptedException) { }
        }
        captureThread = null
        try { record?.stop() } catch (t2: Throwable) { }
        try { record?.release() } catch (t3: Throwable) { }
        record = null
        stopScreenOcr()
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
        try { watchdogHandler.removeCallbacksAndMessages(null) } catch (t0: Throwable) { }
        pendingReq.set(0)
        try { record?.stop() } catch (t: Throwable) { }
        try { record?.release() } catch (t2: Throwable) { }
        record = null
        stopScreenOcr()
        try { projection?.stop() } catch (t3: Throwable) { }
        projection = null
        try { transcribeExecutor.shutdownNow() } catch (t4: Throwable) { }
        Log.i(TAG, "YoutubeAudioCaptureService 종료")
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
