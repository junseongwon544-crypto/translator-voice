// whisper.cpp (Whisper base) 안드로이드 JNI 래퍼
//
// Kotlin 쪽 WhisperEngine 이 부르는 세 가지 일만 한다.
//   1) nativeLoad(path)      : 모델 파일을 mmap 해서 whisper_context 를 만든다 (1회, 백그라운드)
//   2) nativeTranscribe(...) : 16kHz mono float PCM 을 받아 텍스트를 돌려준다 (100% 기기 안)
//   3) nativeFree(ctx)       : 앱이 끝날 때 메모리를 돌려준다
//
// 오디오 녹음(VAD)·언어 선택·페이지 이벤트는 모두 Kotlin(MainActivity) 쪽에서 처리한다.

#include <jni.h>
#include <android/log.h>

#include <cmath>
#include <cstring>
#include <mutex>
#include <string>
#include <vector>

#include "whisper.h"

#define LOG_TAG "WhisperJNI"
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO,  LOG_TAG, __VA_ARGS__)
#define LOGW(...) __android_log_print(ANDROID_LOG_WARN,  LOG_TAG, __VA_ARGS__)
#define LOGE(...) __android_log_print(ANDROID_LOG_ERROR, LOG_TAG, __VA_ARGS__)

// whisper_context 하나를 여러 스레드가 동시에 쓰면 안 된다
static std::mutex g_ctx_mutex;

static std::string trim_text(const std::string & in) {
    size_t b = 0;
    size_t e = in.size();
    while (b < e && (unsigned char) in[b] <= ' ') b++;
    while (e > b && (unsigned char) in[e - 1] <= ' ') e--;
    return in.substr(b, e - b);
}

// Whisper 가 무음에서 자주 뱉는 대표 문구들 — 실제 말이 아니므로 버린다
static bool is_noise_text(const std::string & t) {
    static const char * noise[] = {
            "[BLANK_AUDIO]", "(silence)", "[silence]", "(무음)", "[음악]", "[Music]",
            "(music)", "[SOUND]", "(sound)", "...", "…", "[ Silence ]", "(Silence)",
    };
    for (const char * n : noise) {
        if (t == n) return true;
    }
    return false;
}

extern "C" {

JNIEXPORT jstring JNICALL
Java_com_junseongwon_translatorvoice_WhisperEngine_nativeVersion(JNIEnv * env, jclass) {
    return env->NewStringUTF(whisper_version());
}

JNIEXPORT jlong JNICALL
Java_com_junseongwon_translatorvoice_WhisperEngine_nativeLoad(
        JNIEnv * env, jclass, jstring model_path) {
    if (model_path == nullptr) return 0;

    const char * path = env->GetStringUTFChars(model_path, nullptr);
    if (path == nullptr) return 0;

    whisper_context_params cparams = whisper_context_default_params();
    cparams.use_gpu    = false;   // 폰 CPU 로만 (램·배터리 부담 없이)
    cparams.flash_attn = false;

    const long long t0 = (long long) (clock() * 1000 / CLOCKS_PER_SEC);
    whisper_context * ctx = whisper_init_from_file_with_params(path, cparams);

    env->ReleaseStringUTFChars(model_path, path);

    LOGI("model load %s (%lld ms)", ctx ? "ok" : "FAILED",
         (long long) (clock() * 1000 / CLOCKS_PER_SEC) - t0);
    return reinterpret_cast<jlong>(ctx);
}

JNIEXPORT void JNICALL
Java_com_junseongwon_translatorvoice_WhisperEngine_nativeFree(JNIEnv *, jclass, jlong ptr) {
    auto * ctx = reinterpret_cast<whisper_context *>(ptr);
    if (ctx == nullptr) return;
    {
        std::lock_guard<std::mutex> lock(g_ctx_mutex);
        whisper_free(ctx);
    }
    LOGI("context freed");
}

/**
 * 16kHz mono float PCM(-1.0~1.0) 을 받아 텍스트를 돌려준다.
 * lang 은 "ko", "en", "th" 같은 두 글자 코드 또는 "auto".
 * 말이 없거나 실패하면 빈 문자열.
 */
JNIEXPORT jstring JNICALL
Java_com_junseongwon_translatorvoice_WhisperEngine_nativeTranscribe(
        JNIEnv * env, jclass, jlong ptr, jfloatArray pcm_array, jstring lang_tag, jint n_threads) {
    auto * ctx = reinterpret_cast<whisper_context *>(ptr);
    if (ctx == nullptr || pcm_array == nullptr) return env->NewStringUTF("");

    const jsize n = env->GetArrayLength(pcm_array);
    if (n < WHISPER_SAMPLE_RATE / 4) {          // 0.25초 미만은 버린다
        return env->NewStringUTF("");
    }

    std::vector<float> pcm((size_t) n);
    env->GetFloatArrayRegion(pcm_array, 0, n, pcm.data());

    std::string lang = "auto";
    if (lang_tag != nullptr) {
        const char * c = env->GetStringUTFChars(lang_tag, nullptr);
        if (c != nullptr) {
            if (c[0] != '\0') lang = c;
            env->ReleaseStringUTFChars(lang_tag, c);
        }
    }

    // ---- 인코더 창(audio_ctx) 계산: 말한 길이에 맞춘다 --------------------------
    // audio_ctx 1 은 mel 2칸 = 20ms 다. 기본값 0 은 모델 기본(1500 = 30초)이라
    // 3초짜리 말에도 30초를 통째로 인코딩해서 4~5초가 걸렸다.
    // 여기서는 (말한 길이 + 1.5초 여유) 만큼만 인코딩한다 — 3초 말이면 225(4.5초).
    // 너무 작으면 앞부분만 인코딩되어 뒷말이 잘리므로 최소 128(2.56초)을 보장한다.
    const int max_audio_ctx = whisper_n_audio_ctx(ctx);          // 보통 1500
    const double secs = (double) n / (double) WHISPER_SAMPLE_RATE;
    int audio_ctx = (int) std::lround(((secs + 1.5) / 30.0) * (double) max_audio_ctx);
    if (audio_ctx < 128)  audio_ctx = 128;
    if (audio_ctx > max_audio_ctx) audio_ctx = max_audio_ctx;    // whisper_full 이 -5 로 거절하는 값 방지

    whisper_full_params p = whisper_full_default_params(WHISPER_SAMPLING_GREEDY);
    p.print_progress   = false;
    p.print_realtime   = false;
    p.print_timestamps = false;
    p.print_special    = false;
    p.translate        = false;                 // 인식만 (번역은 ML Kit/AI 가 한다)
    p.language         = lang.c_str();
    p.detect_language  = (lang == "auto");
    p.n_threads        = n_threads > 0 ? n_threads : 6;
    p.audio_ctx        = audio_ctx;             // 위에서 계산한 인코더 창
    p.no_context       = true;                  // 이전 문장을 프롬프트로 쓰지 않는다
    p.single_segment   = true;                  // 짧은 발화는 한 덩어리로 (streaming)
    p.no_timestamps    = true;
    p.suppress_blank   = true;
    p.suppress_nst     = true;
    p.temperature      = 0.0f;                  // 가장 확률 높은 쪽으로만 (빠르게)
    p.temperature_inc  = 0.0f;                  // 실패 시 재시도(=큰 지연) 없음
    p.no_speech_thold  = 0.6f;
    p.greedy.best_of   = 1;

    LOGI("transcribe: %.2fs audio, lang=%s, threads=%d, audio_ctx=%d",
         secs, p.language, p.n_threads, p.audio_ctx);

    const long long t0 = (long long) (clock() * 1000 / CLOCKS_PER_SEC);
    int rc = 0;
    {
        std::lock_guard<std::mutex> lock(g_ctx_mutex);
        rc = whisper_full(ctx, p, pcm.data(), (int) pcm.size());
        if (rc != 0) {
            LOGE("whisper_full failed: %d (audio_ctx=%d, %.2fs)", rc, p.audio_ctx, secs);
            return env->NewStringUTF("");
        }

        std::string out;
        const int segs = whisper_full_n_segments(ctx);
        for (int i = 0; i < segs; i++) {
            const char * t = whisper_full_get_segment_text(ctx, i);
            if (t != nullptr) out += t;
        }
        out = trim_text(out);
        LOGI("transcribe %d segs, %zu chars, %lld ms", segs, out.size(),
             (long long) (clock() * 1000 / CLOCKS_PER_SEC) - t0);

        if (is_noise_text(out)) return env->NewStringUTF("");
        return env->NewStringUTF(out.c_str());
    }
}

JNIEXPORT jboolean JNICALL
Java_com_junseongwon_translatorvoice_WhisperEngine_nativeLangSupported(
        JNIEnv * env, jclass, jstring code) {
    if (code == nullptr) return JNI_FALSE;
    const char * c = env->GetStringUTFChars(code, nullptr);
    if (c == nullptr) return JNI_FALSE;
    const bool ok = whisper_lang_id(c) >= 0;
    env->ReleaseStringUTFChars(code, c);
    return ok ? JNI_TRUE : JNI_FALSE;
}

} // extern "C"
