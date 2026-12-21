package com.junseongwon.translatorvoice

import android.content.Context
import android.util.Log
import java.io.File

/**
 * whisper.cpp (Whisper base, ggml-base-q5_1.bin) — 100% 기기 안 음성인식.
 *
 * 모델은 APK assets/models/ggml-base-q5_1.bin 에 들어 있고(약 57MB),
 * 첫 실행 때 filesDir/models/ 로 한 번만 복사한 뒤 whisper_init_from_file 로 연다.
 * 이후에는 인터넷이 없어도(mmap 된 파일이라) 바로 인식한다.
 */
object WhisperEngine {

    private const val TAG = "WhisperEngine"

    /** 모델은 GitHub Pages 에 올려 두고 첫 실행 때 한 번만 받는다 (APK 80MB 제한때문에 분리). */
    const val MODEL_URL =
        "https://junseongwon544-crypto.github.io/translator-voice/models/ggml-base-q5_1.bin"
    const val EXPECTED_BYTES = 59_707_625L
    const val MODEL_NAME = "ggml-base-q5_1.bin"

    /** 예전처럼 APK assets 에 모델을 번들한 빌드도 그대로 쓸 수 있게 둔다. */
    private const val ASSET_MODEL = "models/ggml-base-q5_1.bin"
    private const val MIN_MODEL_BYTES = 20L * 1024 * 1024      // 이보다 작으면 깨진 파일로 본다

    @Volatile private var libLoaded = false
    @Volatile private var libTried = false
    @Volatile private var ctx: Long = 0L
    @Volatile private var loadState = 0                       // 0=대기 1=여는 중 2=준비 3=실패
    @Volatile var lastError: String? = null
        private set

    // 6스레드까지 쓴다 (요즘 폰은 8코어) — 인코더가 줄어든 만큼 스레드를 늘려 체감 지연을 더 줄인다
    val threads: Int = minOf(6, Runtime.getRuntime().availableProcessors())
    private val activeCalls = java.util.concurrent.atomic.AtomicInteger(0)

    /**
     * v131: whisper_context 하나(mmap 된 모델·상태)에 두 스레드가 동시에 들어가면 whisper.cpp 안에서
     * SIGSEGV 가 나 앱이 그냥 꺼진다. 오프라인에서는 인식이 겹치기 쉽다(취소 직후 새 녹음 시작,
     * 켜놓기·자동 대화의 연속 듣기, 모델을 새로 여는 순간). 그래서 nativeTranscribe 호출 전체를
     * 이 잠금으로 한 줄로 세운다. 잠금을 잡은 채로 부르므로 두 호출이 같은 ctx 를 동시에 쓰지 않는다.
     */
    private val transcribeLock = Any()

    private external fun nativeLoad(path: String): Long
    private external fun nativeFree(ctx: Long)
    private external fun nativeTranscribe(ctx: Long, pcm: FloatArray, lang: String, threads: Int): String
    private external fun nativeLangSupported(code: String): Boolean
    private external fun nativeVersion(): String

    // ---------------------------------------------------------------- 라이브러리

    @Synchronized
    fun loadLibrary(): Boolean {
        if (libLoaded) return true
        if (libTried) return false
        libTried = true
        libLoaded = try {
            System.loadLibrary("whisper_jni")
            Log.i(TAG, "whisper.cpp ${version()} / threads=$threads")
            true
        } catch (t: Throwable) {
            lastError = "lib:${t.message}"
            Log.w(TAG, "libwhisper_jni 로드 실패: ${t.message}")
            false
        }
        return libLoaded
    }

    fun version(): String = try {
        if (libLoaded) nativeVersion() else "?"
    } catch (t: Throwable) {
        "?"
    }

    /** 이 기기에서 Whisper 음성인식을 쓸 수 있는지 (모델 번들 확인 포함). */
    /** 음성인식 엔진을 쓸 수 있는 기기인지 (네이티브 라이브러리 로드 성공 여부). */
    fun available(context: Context): Boolean = loadLibrary()

    /** Whisper 모델 파일이 기기에 내려와 있는지. */
    fun hasModel(context: Context): Boolean {
        val f = modelFile(context)
        if (f.exists() && f.length() >= MIN_MODEL_BYTES) return true
        return assetSize(context) >= MIN_MODEL_BYTES
    }

    // ---------------------------------------------------------------- 모델 파일

    fun modelFile(context: Context): File = File(File(context.filesDir, "models"), MODEL_NAME)

    /** assets 에 든 모델의 정확한 바이트 수 (noCompress 로 넣어 두어 openFd 가 바로 된다). */
    fun assetSize(context: Context): Long = try {
        context.assets.openFd(ASSET_MODEL).use { it.length }
    } catch (t: Throwable) {
        -1L
    }

    /**
     * 모델 파일을 준비한다.
     *  1) 이미 filesDir 에 있으면 그대로
     *  2) APK 에 번들한 빌드면 assets → filesDir 복사 (whisper.cpp 는 mmap 할 실제 파일 경로가 필요)
     *  3) 아니면 GitHub Pages 에서 내려받는다 (첫 실행에 한 번, 57MB)
     */
    fun ensureModel(context: Context): File? {
        val dst = modelFile(context)
        val want = assetSize(context)
        val good = dst.exists() && dst.length() >= MIN_MODEL_BYTES &&
            ((want > 0 && dst.length() == want) || (want <= 0 && dst.length() == EXPECTED_BYTES))
        if (good) return dst
        if (dst.exists() && dst.length() < MIN_MODEL_BYTES) dst.delete()

        val dir = dst.parentFile
        if (dir != null && !dir.exists()) dir.mkdirs()
        val tmp = File(dir, "$MODEL_NAME.tmp")
        if (tmp.exists()) tmp.delete()
        val started = System.currentTimeMillis()

        val ok = if (want >= MIN_MODEL_BYTES) {
            copyAsset(context, tmp)
        } else {
            downloadModel(context, tmp)
        }
        if (!ok) {
            tmp.delete()
            if (lastError == null) lastError = "model_unavailable"
            return null
        }

        val size = tmp.length()
        if (size < MIN_MODEL_BYTES) {
            tmp.delete()
            lastError = "model_short:$size"
            Log.w(TAG, "모델 준비 실패 (짧음): $size bytes")
            return null
        }
        if (dst.exists()) dst.delete()
        if (!tmp.renameTo(dst)) {
            // rename 이 안 되는 파일 시스템이면 한 번 더 복사
            tmp.copyTo(dst, overwrite = true)
            tmp.delete()
        }
        Log.i(TAG, "모델 준비 완료 ${size / (1024 * 1024)}MB, ${System.currentTimeMillis() - started}ms")
        return dst
    }

    /** GitHub Pages 에서 모델을 받아 tmp 에 쓴다. */
    private fun downloadModel(context: Context, tmp: File): Boolean {
        if (!isOnline(context)) {
            lastError = "offline"
            Log.i(TAG, "모델 다운로드 보류 — 인터넷 없음 (다음 실행에 다시 시도)")
            return false
        }
        var conn: java.net.HttpURLConnection? = null
        return try {
            conn = (java.net.URL(MODEL_URL).openConnection() as java.net.HttpURLConnection).apply {
                connectTimeout = 15_000
                readTimeout = 30_000
                instanceFollowRedirects = true
                setRequestProperty("User-Agent", "JuneBee/1.0.3 (Android)")
            }
            val code = conn.responseCode
            if (code != 200) {
                lastError = "model_http_$code"
                Log.w(TAG, "모델 다운로드 HTTP $code")
                return false
            }
            var written = 0L
            val buf = ByteArray(1 shl 16)
            conn.inputStream.use { input ->
                tmp.outputStream().use { out ->
                    while (true) {
                        val n = input.read(buf)
                        if (n <= 0) break
                        out.write(buf, 0, n)
                        written += n
                    }
                }
            }
            Log.i(TAG, "모델 다운로드 $written bytes: $MODEL_URL")
            if (written < EXPECTED_BYTES * 9 / 10) {
                lastError = "model_download_short:$written"
                return false
            }
            true
        } catch (t: Throwable) {
            lastError = "model_download:${t.message}"
            Log.w(TAG, "모델 다운로드 실패: ${t.message}")
            false
        } finally {
            try {
                conn?.disconnect()
            } catch (t: Throwable) {
                // 무시
            }
        }
    }

    private fun isOnline(context: Context): Boolean {
        return try {
            val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as? android.net.ConnectivityManager
            val active = cm?.activeNetwork
            if (active == null) {
                false
            } else {
                val caps = cm.getNetworkCapabilities(active)
                caps?.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET) ?: false
            }
        } catch (t: Throwable) {
            true
        }
    }

    /** assets → 파일. noCompress 로 넣어 두었으므로 openFd 로 바로 스트림 복사한다. */
    private fun copyAsset(context: Context, tmp: File): Boolean {
        try {
            context.assets.openFd(ASSET_MODEL).use { afd ->
                java.io.FileInputStream(afd.fileDescriptor).use { input ->
                    val channel = input.channel
                    channel.position(afd.startOffset)
                    tmp.outputStream().use { out ->
                        val buf = java.nio.ByteBuffer.allocate(1 shl 16)
                        var left = afd.declaredLength
                        while (left > 0) {
                            buf.clear()
                            if (left < buf.capacity()) buf.limit(left.toInt())
                            val read = channel.read(buf)
                            if (read <= 0) break
                            out.write(buf.array(), 0, read)
                            left -= read
                        }
                    }
                }
            }
            return true
        } catch (t: Throwable) {
            // 에셋이 압축돼 있으면 openFd 가 안 되니 일반 스트림으로
            return try {
                context.assets.open(ASSET_MODEL).use { input ->
                    tmp.outputStream().use { out -> input.copyTo(out, 1 shl 16) }
                }
                true
            } catch (t2: Throwable) {
                lastError = "model_copy:${t2.message}"
                Log.w(TAG, "모델 복사 실패: ${t2.message}")
                false
            }
        }
    }

    // ---------------------------------------------------------------- 컨텍스트

    /** 모델을 백그라운드에서 한 번 연다 (앱이 뜨자마자 불러 두면 첫 인식이 빠르다). */
    fun preload(context: Context) {
        if (!loadLibrary()) return
        synchronized(this) {
            if (loadState == 1 || loadState == 2) return
            loadState = 1
        }
        Thread({
            val file = ensureModel(context)
            if (file == null) {
                loadState = 3
                return@Thread
            }
            val started = System.currentTimeMillis()
            val c = try {
                nativeLoad(file.absolutePath)
            } catch (t: Throwable) {
                lastError = "init:${t.message}"
                0L
            }
            if (c != 0L) {
                ctx = c
                loadState = 2
                Log.i(TAG, "whisper context 준비 ${System.currentTimeMillis() - started}ms")
            } else {
                loadState = 3
                if (lastError == null) lastError = "init_failed"
                Log.w(TAG, "whisper context 열기 실패")
            }
        }, "whisper-preload").start()
    }

    /** 모델이 열릴 때까지 잠깐 기다린다. 준비되면 true. */
    fun awaitReady(timeoutMs: Long): Boolean {
        val deadline = System.currentTimeMillis() + timeoutMs
        while (System.currentTimeMillis() < deadline) {
            if (loadState == 2) return true
            if (loadState == 3) return false
            try {
                Thread.sleep(40)
            } catch (e: InterruptedException) {
                return false
            }
        }
        return loadState == 2
    }

    fun isReady(): Boolean = loadState == 2 && ctx != 0L

    fun release() {
        val c = ctx
        ctx = 0L
        loadState = 0
        if (c == 0L) return
        if (activeCalls.get() > 0) {
            // 인식이 도는 중이면 메모리만 놓아 두고 정리는 프로세스 종료에 맡긴다 (crash 방지)
            Log.i(TAG, "인식 중이라 정리는 건너뛴다")
            return
        }
        try {
            nativeFree(c)
        } catch (t: Throwable) {
            Log.w(TAG, "free 실패: ${t.message}")
        }
    }

    // ---------------------------------------------------------------- 인식

    /** "ko-KR" → "ko" 처럼 Whisper 가 아는 두 글자 코드로. 모르는 언어면 "auto". */
    fun whisperLang(langTag: String): String {
        val tag = langTag.trim()
        if (tag.isEmpty()) return "ko"
        var code = tag.substringBefore('-').substringBefore('_').lowercase()
        when (code) {
            "zh" -> code = "zh"
            "fil", "tl" -> code = "tl"
            "iw" -> code = "he"
            "in" -> code = "id"
            "ji" -> code = "yi"
            "jw", "jv" -> code = "jw"          // v308: speak 태그 jv-ID · 자바어 자동감지 jv 모두 Whisper 코드 jw 로
            "nb", "nn" -> code = "no"
            "pt" -> code = "pt"
        }
        if (code == "auto") return "auto"
        return try {
            if (libLoaded && nativeLangSupported(code)) code else "auto"
        } catch (t: Throwable) {
            "auto"
        }
    }

    /**
     * 16kHz mono float PCM 을 인식한다. 실패하거나 말이 없으면 빈 문자열.
     * 무거운 호출이므로 반드시 워커 스레드에서 부른다.
     */
    fun transcribe(pcm: FloatArray, langTag: String): String {
        if (!isReady() && !awaitReady(8000)) return ""
        val c = ctx
        if (c == 0L || pcm.isEmpty()) return ""
        activeCalls.incrementAndGet()
        return try {
            synchronized(transcribeLock) {          // v131: 동시 인식 금지 (SIGSEGV 방지)
                val live = ctx                       // 기다리는 사이 정리됐을 수 있다
                if (live == 0L) ""
                else nativeTranscribe(live, pcm, whisperLang(langTag), threads)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "인식 실패: ${t.message}")
            ""
        } finally {
            activeCalls.decrementAndGet()
        }
    }
}
