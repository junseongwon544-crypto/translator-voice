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

#include <algorithm>
#include <cmath>
#include <cctype>
#include <cstring>
#include <mutex>
#include <string>
#include <thread>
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
static std::string norm_text(const std::string & in) {
    std::string out;
    for (char c : in) {
        if (c == '.' || c == ',' || c == '!' || c == '?' || c == '"' || c == '\'' ||
            c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '-')
            continue;
        out += (char) std::tolower((unsigned char) c);
    }
    return out;
}

// v308: UTF-8 글자 단위 판정에 쓴다 (정의는 아래 utf8_split)
static std::vector<std::string> utf8_split(const std::string & s);

static bool is_noise_text(const std::string & t) {
    static const char * noise[] = {
            "[BLANK_AUDIO]", "(silence)", "[silence]", "(무음)", "[음악]", "[Music]",
            "(music)", "[SOUND]", "(sound)", "...", "…", "[ Silence ]", "(Silence)",
            // 무음 구간에서 되돌이로 나오던 대표 환각 문구 (한국어·영어)
            //   v301: 정상 인사말("감사합니다" · "고맙습니다" · "Thank you")은 이 무조건 목록에서 빼고
            //         is_greeting_text + nativeTranscribe 의 신뢰도 조건으로 따로 판단한다.
            "시청해주셔서 감사합니다", "시청해 주셔서 감사합니다", "구독과 좋아요 부탁드립니다",
            "다음 영상에서 만나요", "자막 제공", "자막제공", "한국어 자막", "MBC 뉴스", "KBS 뉴스",
            "Thanks for watching.", "Thanks for watching!",
            "Thank you for watching.", "Please subscribe.", "Subtitles by the Amara.org community",
            // 무음·잡음에서 Whisper 가 자주 지어내는 방송·유튜브 상투구 (v107)
            "MBC 뉴스", "KBS 뉴스", "SBS 뉴스", "YTN 뉴스", "MBN 뉴스", "JTBC 뉴스",
            "MBC뉴스", "KBS뉴스", "SBS뉴스", "YTN뉴스", "MBN뉴스", "JTBC뉴스",
            "구독과 좋아요", "좋아요와 구독", "구독 좋아요",
            "다음 영상에서 만나요", "다음 영상에서 만나요.", "오늘도 시청해 주셔서 감사합니다",
            "영상 시청해 주셔서 감사합니다", "영상 시청해주셔서 감사합니다",
            "구독과 좋아요 부탁드립니다.", "구독과 좋아요 눌러 주세요", "좋아요와 구독 부탁드립니다",
            "MBC 뉴스 김성현입니다", "KBS 뉴스입니다", "SBS 뉴스입니다", "YTN입니다",
            "Like and subscribe", "Thanks for watching", "Please like and subscribe",
            "Don't forget to subscribe", "See you in the next video", "Subtitles by",
    };
    const std::string n = norm_text(t);
    if (n.empty()) return true;
    for (const char * s : noise) {
        if (t == s) return true;
        if (n == norm_text(s)) return true;
    }
    // v308: 반복 환각 판정은 UTF-8 '글자' 단위로 한다.
    //   예전에는 바이트 수(6~8) 기준이라 3바이트 한자 2개("谢谢" = 6바이트)도 반복으로 보고
    //   통째로 지웠다(P0 — 84개 언어 정상 발화 192건 중 28건 삭제).
    //   이제는 공백으로 나눈 토막 안에서 같은 글자가 4번 이상 연속인 경우만 환각으로 본다.
    //   ("aaaa" · "아아아아" · "ㅋㅋㅋㅋ" 는 걸러지고 "Oo oo" · "Hello hello" · "네네" · "ありがとう" 는 통과)
    //   한자(CJK)는 "谢谢谢谢" 같은 정상 겹말이 있어 6번 이상 연속일 때만 버린다.
    {
        std::vector<std::string> toks;
        std::string cur;
        for (char c : t) {
            if (c == ' ' || c == '\t' || c == '\n' || c == '\r') {
                if (!cur.empty()) { toks.push_back(cur); cur.clear(); }
            } else {
                cur += c;
            }
        }
        if (!cur.empty()) toks.push_back(cur);
        for (const std::string & tok : toks) {
            const std::vector<std::string> tc = utf8_split(tok);
            size_t run = 1;
            for (size_t i = 1; i < tc.size(); i++) {
                if (norm_text(tc[i]) == norm_text(tc[i - 1])) {
                    run++;
                    if (run >= 4) {
                        const unsigned char c0 = (unsigned char) tc[i][0];
                        const bool cjk = (tc[i].size() == 3 && c0 >= 0xE4 && c0 <= 0xE9);
                        if (!cjk || run >= 6) return true;
                    }
                } else {
                    run = 1;
                }
            }
        }
    }
    return false;
}

// v308: 한 단어짜리 방송·구독·유튜브 상투어는 정상 여행 회화로도 나올 수 있어
//   무조건 버리지 않고, 모델이 '말소리 아님'으로 봤거나(no_speech_prob 높음) 오디오가 너무 짧을 때만 버린다.
static bool is_weak_noise_text(const std::string & t) {
    static const char * weak[] = {
            "MBC", "KBS", "SBS", "YTN", "MBN", "JTBC", "EBS",
            "구독", "좋아요", "알림", "알림 설정", "알림설정",
            "수고하셨습니다", "수고 하셨습니다", "영상", "자막", "방송", "시청",
            "Subscribe",
    };
    const std::string n = norm_text(t);
    if (n.empty()) return false;
    for (const char * s : weak) {
        if (t == s || n == norm_text(s)) return true;
    }
    return false;
}

// ---- v301: 정상 인사말은 실제 말이면 살린다 -----------------------------------
//   예전에는 "감사합니다" · "고맙습니다" · "Thank you." 도 무음 환각 목록에 있어서
//   오프라인(Whisper)에서 정확히 인식돼도 빈 문자열로 지워졌다.
//   이제는 인사말인지만 판별하고, 버릴지는 nativeTranscribe 가 맥락으로 정한다:
//     · 그 구간의 no_speech_prob > 0.30 (모델이 '말소리가 아니다'라고 봄)  또는
//     · 들린 오디오가 0.6초 미만 (짧은 잡음·숨소리)                          또는
//     · 같은 인사말이 되풀이됨 ("감사합니다. 감사합니다. …")
static bool is_greeting_text(const std::string & t) {
    static const char * greetings[] = {
            "감사합니다", "감사합니다.", "고맙습니다", "고맙습니다.",
            "Thank you", "Thank you.", "Thank you!",
    };
    const std::string n = norm_text(t);
    if (n.empty()) return false;
    for (const char * s : greetings) {
        if (t == s || n == norm_text(s)) return true;
    }
    return false;
}

// 정규화한 글자가 같은 토막의 반복인지 확인 ("감사합니다감사합니다" 같은 되풀이 환각)
static bool is_repeat_token_text(const std::string & t) {
    // v308: UTF-8 글자 단위 · 같은 토막이 3번 이상 반복될 때만 되풀이 환각으로 본다
    //   ("Thank you thank you" 처럼 한 번 되풀이한 정상 발화는 greeting gate 에서 살린다)
    const std::vector<std::string> ch = utf8_split(norm_text(t));
    if (ch.size() < 6) return false;
    for (size_t len = 2; len <= 12 && len * 3 <= ch.size(); len++) {
        if (ch.size() % len != 0) continue;
        bool same = true;
        for (size_t i = len; i < ch.size() && same; i++) {
            if (ch[i] != ch[i % len]) same = false;
        }
        if (same) return true;
    }
    return false;
}

// ---- decoder 되풀이(loop) 접기 ------------------------------------------------
// Whisper 가 같은 말을 연달아 15번 뱉는 경우가 있다.
//   "내가 하는 말 잘 들어. 내가 하는 말 잘 들어. …" → "내가 하는 말 잘 들어."
// 문장 단위와 '같은 토막' 단위로, 붙어 있는 되풀이를 하나만 남긴다.
static bool ends_sentence_at(const std::string & s, size_t i) {
    const char c = s[i];
    if (c == '.' || c == '!' || c == '?' || c == '\n' || c == '\r') return true;
    // 。(E3 80 82) ！(EF BC 81) ？(EF BC 9F)
    if (i >= 2) {
        const unsigned char a = (unsigned char) s[i - 2];
        const unsigned char b = (unsigned char) s[i - 1];
        const unsigned char d = (unsigned char) s[i];
        if (a == 0xE3 && b == 0x80 && d == 0x82) return true;
        if (a == 0xEF && b == 0xBC && (d == 0x81 || d == 0x9F)) return true;
    }
    return false;
}

// 바로 앞과 같은 문장이 또 나오면 버린다 (문장 부호 포함 문장 단위)
static std::string collapse_same_sentences(const std::string & in) {
    std::vector<std::string> parts;
    std::string cur;
    for (size_t i = 0; i < in.size(); i++) {
        cur += in[i];
        if (ends_sentence_at(in, i)) { parts.push_back(cur); cur.clear(); }
    }
    if (!cur.empty()) parts.push_back(cur);

    std::string out;
    std::string prev_norm;
    for (const std::string & part : parts) {
        const std::string n = norm_text(part);
        if (!prev_norm.empty() && n.size() >= 6 && n == prev_norm) continue;
        out += part;
        prev_norm = n;
    }
    return out;
}

// ---- UTF-8 도우미 (한국어·태국어·중국어는 한 글자가 2~4바이트라 글자 단위로 세야 한다) ----
static size_t utf8_char_len(unsigned char c) {
    if ((c & 0x80) == 0) return 1;
    if ((c & 0xE0) == 0xC0) return 2;
    if ((c & 0xF0) == 0xE0) return 3;
    if ((c & 0xF8) == 0xF0) return 4;
    return 1;
}

static std::vector<std::string> utf8_split(const std::string & s) {
    std::vector<std::string> out;
    size_t i = 0;
    while (i < s.size()) {
        size_t l = utf8_char_len((unsigned char) s[i]);
        if (l < 1 || i + l > s.size()) l = 1;
        out.push_back(s.substr(i, l));
        i += l;
    }
    return out;
}

// 4글자(UTF-8 글자) 이상 같은 토막이 연달아 2번 이상 나오면 첫 번째만 남긴다.
//   "말 잘 들어 말 잘 들어 말 잘 들어" → "말 잘 들어"
//   "สวัสดีครับสวัสดีครับ" → "สวัสดีครับ" (띄어쓰기가 없는 태국어도 접힌다)
static std::string collapse_char_repeats(const std::string & in, size_t min_chars) {
    std::vector<std::string> ch = utf8_split(in);
    if (ch.size() < min_chars * 2) return in;
    for (int guard = 0; guard < 32; guard++) {
        bool changed = false;
        const size_t n = ch.size();
        for (size_t len = n / 2; len >= min_chars && !changed; len--) {
            for (size_t start = 0; start + len * 2 <= n; start++) {
                size_t k = 1;
                while (start + len * (k + 1) <= n) {
                    bool same = true;
                    for (size_t j = 0; j < len && same; j++) {
                        if (ch[start + j] != ch[start + len * k + j]) same = false;
                    }
                    if (!same) break;
                    k++;
                }
                if (k >= 2) {
                    ch.erase(ch.begin() + start + len, ch.begin() + start + len * k);
                    changed = true;
                    break;
                }
            }
        }
        if (!changed) break;
    }
    std::string out;
    for (const std::string & c : ch) out += c;
    return out;
}

// 2단어 이상 같은 토막이 연달아 2번 이상 나오면 첫 번째만 남긴다.
//   "I love you I love you I love you" → "I love you"
static std::string collapse_word_repeats(const std::string & in, size_t min_words) {
    std::vector<std::string> w;
    std::string cur;
    for (char c : in) {
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') {
            if (!cur.empty()) { w.push_back(cur); cur.clear(); }
        } else {
            cur += c;
        }
    }
    if (!cur.empty()) w.push_back(cur);
    if (w.size() < min_words * 2) return in;

    for (int guard = 0; guard < 32; guard++) {
        bool changed = false;
        const size_t n = w.size();
        for (size_t len = n / 2; len >= min_words && !changed; len--) {
            for (size_t start = 0; start + len * 2 <= n; start++) {
                size_t k = 1;
                while (start + len * (k + 1) <= n) {
                    bool same = true;
                    for (size_t j = 0; j < len && same; j++) {
                        if (w[start + j] != w[start + len * k + j]) same = false;
                    }
                    if (!same) break;
                    k++;
                }
                if (k >= 2) {
                    w.erase(w.begin() + start + len, w.begin() + start + len * k);
                    changed = true;
                    break;
                }
            }
        }
        if (!changed) break;
    }
    std::string out;
    for (size_t i = 0; i < w.size(); i++) {
        if (i > 0) out += ' ';
        out += w[i];
    }
    return out;
}

static std::string dedupe_repeats(const std::string & in) {
    std::string s = collapse_same_sentences(in);
    s = collapse_word_repeats(s, 2);          // 2단어 이상 되풀이
    s = collapse_char_repeats(s, 4);          // 4글자 이상 되풀이 (띄어쓰기 없는 언어)
    // 접힌 뒤 다시 붙어 생긴 되풀이를 한 번 더 정리
    s = collapse_same_sentences(s);
    s = collapse_word_repeats(s, 2);
    s = collapse_char_repeats(s, 4);
    return trim_text(s);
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
    // 3초짜리 말에도 30초를 통째로 인코딩해서 4~5초가 걸렸다 (v111 에서 더 줄였다).
    const int max_audio_ctx = whisper_n_audio_ctx(ctx);          // 보통 1500
    const double secs = (double) n / (double) WHISPER_SAMPLE_RATE;
    // 말한 길이 + 1초만 인코딩한다 (audio_ctx 1 = mel 2칸 = 20ms).
    // 30초를 통째로 인코딩하던 기본값(0)에서는 3~5초가 걸렸다 — 2초 말이면 150(3초)만 쓴다.
    int audio_ctx = (int) std::lround((secs + 1.0) * 50.0);
    if (audio_ctx < 128)  audio_ctx = 128;                       // 최소 2.56초 (첫말이 잘리지 않게)
    if (audio_ctx > max_audio_ctx) audio_ctx = max_audio_ctx;    // whisper_full 이 -5 로 거절하는 값 방지

    // 스레드는 2~6개로 묶는다 (코어가 적은 폰에서 스레드 경합으로 더 느려지지 않게)
    int hw = (int) std::thread::hardware_concurrency();
    if (hw <= 0) hw = 4;
    const int want_threads = n_threads > 0 ? (int) n_threads : hw;
    const int use_threads = std::min(6, std::max(2, want_threads));

    whisper_full_params p = whisper_full_default_params(WHISPER_SAMPLING_GREEDY);
    p.print_progress   = false;
    p.print_realtime   = false;
    p.print_timestamps = false;
    p.print_special    = false;
    p.translate        = false;                 // 인식만 (번역은 ML Kit/AI 가 한다)
    p.language         = lang.c_str();
    p.detect_language  = (lang == "auto");
    p.n_threads        = use_threads;
    p.audio_ctx        = audio_ctx;             // 위에서 계산한 인코더 창
    p.no_context       = true;                  // 이전 문장을 프롬프트로 쓰지 않는다
    p.single_segment   = false;                 // 한 덩어리로 몰면 문장 끝(EOT)을 못 내고 같은 말을 되풀이한다 → 여러 조각으로 끊게 둔다
    p.max_tokens       = std::max(24, std::min(128, (int) (secs * 14.0) + 16));  // 2초 말은 최대 44토큰 — 되풀이로 200토큰까지 가는 것을 막는다
    p.entropy_thold    = 2.2f;                  // 되풀이가 심한 출력은 버린다 (낮출수록 엄격)
    p.logprob_thold    = -0.8f;
    p.no_timestamps    = true;
    p.suppress_blank   = true;
    p.suppress_nst     = true;
    p.temperature      = 0.0f;                  // 가장 확률 높은 쪽으로만 (빠르게)
    p.temperature_inc  = 0.0f;                  // 실패 시 재시도(=큰 지연·환각 되풀이) 없음
    p.no_speech_thold  = 0.55f;                 // '여기는 말소리가 아니다' 확률이 이보다 높으면 버린다
    p.greedy.best_of   = 1;
    p.beam_search.beam_size = 1;                // (GREEDY 라 쓰지 않지만 명시)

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
        std::string acc_norm;               // 세그먼트를 넘나드는 되풀이를 잡으려고 정규화한 글자를 모아 둔다
        float max_no_speech = 0.0f;         // v301: 남긴 세그먼트 중 가장 큰 '말소리 아님' 확률
        const int segs = whisper_full_n_segments(ctx);
        for (int i = 0; i < segs; i++) {
            // 무음·잡음 구간에서 Whisper 가 지어내는 문장(환각)을 버린다:
            // 모델이 스스로 "이 구간은 말소리가 아니다"라고 본 확률이 높으면 그 세그먼트는 건너뛴다.
            const float no_speech = whisper_full_get_segment_no_speech_prob(ctx, i);
            if (no_speech > 0.45f) {
                LOGI("seg %d dropped: no_speech_prob=%.2f", i, no_speech);
                continue;
            }
            if (no_speech > max_no_speech) max_no_speech = no_speech;
            const char * t = whisper_full_get_segment_text(ctx, i);
            if (t == nullptr) continue;
            const std::string seg = t;
            const std::string seg_norm = norm_text(seg);
            if (seg_norm.empty()) continue;
            // 바로 앞 세그먼트와 같은 말(또는 이미 들은 말의 뒷부분)이 또 나오면 버린다:
            //   "내가 하는 말 잘 들어. / 내가 하는 말 잘 들어. …" 가 세그먼트마다 되풀이되던 것 (v111)
            if (acc_norm.size() >= seg_norm.size() &&
                acc_norm.compare(acc_norm.size() - seg_norm.size(), seg_norm.size(), seg_norm) == 0) {
                LOGI("seg %d dropped: repeat of previous segment", i);
                continue;
            }
            acc_norm += seg_norm;
            if (acc_norm.size() > 1024) acc_norm.erase(0, acc_norm.size() - 1024);
            out += seg;
        }
        out = trim_text(out);
        const std::string raw_out = out;    // v301: 접기 전 원문 — 인사말 되풀이 환각 판정용
        const int audio_ms = (int) std::lround(secs * 1000.0);   // v301: 들린 오디오 길이(0.6초 미만 = 저신뢰)
        // decoder 되풀이("내가 하는 말 잘 들어. …" ×15) 를 하나로 접는다
        const std::string folded = dedupe_repeats(out);
        if (folded.size() != out.size()) {
            LOGI("repeat folding: %zu -> %zu chars", out.size(), folded.size());
            out = folded;
        }
        LOGI("transcribe %d segs, %zu chars, %lld ms", segs, out.size(),
             (long long) (clock() * 1000 / CLOCKS_PER_SEC) - t0);

        if (is_noise_text(out)) return env->NewStringUTF("");
        // v308: 약한 상투어(좋아요·영상·Subscribe 등)는 저신뢰(무음 확률 높음·0.6초 미만)일 때만 버린다
        if (is_weak_noise_text(out) && (max_no_speech > 0.30f || audio_ms < 600)) {
            LOGI("weak noise dropped: no_speech=%.2f audio_ms=%d", max_no_speech, audio_ms);
            return env->NewStringUTF("");
        }
        // v301: 정상 인사말(감사합니다 · 고맙습니다 · Thank you)은 실제 말이면 그대로 돌려준다.
        //   무음 환각은 ① 모델이 말소리가 아니라고 본 확률이 높거나(no_speech_prob > 0.30)
        //              ② 들린 구간이 너무 짧거나(audio_ms < 600 · voicedMs<600 대리값)
        //              ③ 같은 인사말이 되풀이된 경우에만 버린다.
        if (is_greeting_text(out)) {
            const bool repeated = (folded.size() != raw_out.size()) || is_repeat_token_text(raw_out);
            if (max_no_speech > 0.30f || audio_ms < 600 || repeated) {
                LOGI("greeting dropped: no_speech=%.2f audio_ms=%d repeated=%d",
                     max_no_speech, audio_ms, (int) repeated);
                return env->NewStringUTF("");
            }
            LOGI("greeting kept: no_speech=%.2f audio_ms=%d", max_no_speech, audio_ms);
        }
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
