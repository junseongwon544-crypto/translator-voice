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
    const val ASSET_MODEL = "models/ggml-base-q5_1.bin"
    private const val MODEL_NAME = "ggml-base-q5_1.bin"
    private const val MIN_MODEL_BYTES = 20L * 1024 * 1024      // 이보다 작으면 깨진 파일로 본다

    @Volatile private var libLoaded = false
    @Volatile private var libTried = false
    @Volatile private var ctx: Long = 0L
    @Volatile private var loadState = 0                       // 0=대기 1=여는 중 2=준비 3=실패
    @Volatile var lastError: String? = null
        private set

    val threads: Int = minOf(4, Runtime.getRuntime().availableProcessors())
    private val activeCalls = java.util.concurrent.atomic.AtomicInteger(0)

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
    fun available(context: Context): Boolean {
        if (!loadLibrary()) return false
        return try {
            modelFile(context).let { it.exists() && it.length() >= MIN_MODEL_BYTES } ||
                assetSize(context) >= MIN_MODEL_BYTES
        } catch (t: Throwable) {
            false
        }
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
     * assets → filesDir/models/ 복사 (이미 있으면 건너뛴다).
     * whisper.cpp 는 mmap 할 수 있는 실제 파일 경로를 필요로 한다.
     */
    fun ensureModel(context: Context): File? {
        val dst = modelFile(context)
        val want = assetSize(context)
        if (dst.exists() && dst.length() >= MIN_MODEL_BYTES && (want <= 0 || dst.length() == want)) {
            return dst
        }
        return try {
            val dir = dst.parentFile
            if (dir != null && !dir.exists()) dir.mkdirs()
            val tmp = File(dir, "$MODEL_NAME.tmp")
            if (tmp.exists()) tmp.delete()
            val started = System.currentTimeMillis()
            copyAsset(context, tmp)
            val size = tmp.length()
            if (size < MIN_MODEL_BYTES) {
                tmp.delete()
                lastError = "model_copy_short:$size"
                Log.w(TAG, "모델 복사 실패 (짧음): $size bytes")
                return null
            }
            if (dst.exists()) dst.delete()
            if (!tmp.renameTo(dst)) {
                // rename 이 안 되는 파일 시스템이면 한 번 더 복사
                tmp.copyTo(dst, overwrite = true)
                tmp.delete()
            }
            Log.i(TAG, "모델 준비 완료 ${size / (1024 * 1024)}MB, ${System.currentTimeMillis() - started}ms")
            dst
        } catch (t: Throwable) {
            lastError = "model_copy:${t.message}"
            Log.w(TAG, "모델 복사 실패: ${t.message}")
            null
        }
    }

    /** assets → 파일. noCompress 로 넣어 두었으므로 openFd 로 바로 스트림 복사한다. */
    private fun copyAsset(context: Context, tmp: File) {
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
        } catch (t: Throwable) {
            // 에셋이 압축돼 있으면 openFd 가 안 되니 일반 스트림으로
            context.assets.open(ASSET_MODEL).use { input ->
                tmp.outputStream().use { out -> input.copyTo(out, 1 shl 16) }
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
            "jw" -> code = "jw"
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
            nativeTranscribe(c, pcm, whisperLang(langTag), threads)
        } catch (t: Throwable) {
            Log.w(TAG, "인식 실패: ${t.message}")
            ""
        } finally {
            activeCalls.decrementAndGet()
        }
    }
}
