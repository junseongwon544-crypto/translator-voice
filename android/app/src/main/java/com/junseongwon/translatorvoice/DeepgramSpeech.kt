package com.junseongwon.translatorvoice

import android.content.Context
import android.media.AudioDeviceInfo
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.MediaRecorder
import android.media.audiofx.AcousticEchoCanceler
import android.media.audiofx.NoiseSuppressor
import android.os.Build
import android.os.SystemClock
import android.util.Log
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import okio.ByteString
import okio.ByteString.Companion.toByteString
import org.json.JSONObject
import java.util.ArrayDeque
import java.util.Collections
import java.util.WeakHashMap
import java.util.concurrent.TimeUnit
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.pow
import kotlin.math.sqrt

/**
 * v204 ⚡ 실시간 WebSocket 스트리밍 — 말하는 즉시 Deepgram Nova-3 로 받아 적는다.
 *
 *   · v201: 녹음이 끝난 PCM 을 44바이트 WAV 한 덩이로 HTTPS POST → 말 끝난 뒤 1.5~2.5초
 *   · v204: AudioRecord 로 읽은 20ms PCM(linear16)을 **읽는 즉시** wss://api.deepgram.com/v1/listen
 *     바이너리 프레임으로 보낸다. 말이 끝나는 순간(endpointing) 서버가 speech_final 을 돌려주므로
 *     최종 결과가 거의 바로 온다.
 *   · v221: 🎧 이어폰 모드 — VOICE_COMMUNICATION 소스 · NoiseSuppressor/AEC · 소프트웨어 노이즈 게이트
 *   · v226: 🎧 이어폰 모드 듀얼 스트림 — language=multi 는 한국어(ko)를 지원하지 않아 아랍/페르시아어
 *     환각을 일으켰다("집에 가는데?" → چی به قانونه؟). 그래서 이어폰 모드에서는 화면이 넘긴
 *     두 언어(sl·tl, 예: ko + en)를 각각 **별도의 Deepgram 세션 2개**로 동시에 열어 같은 PCM 을
 *     양쪽에 보내고, **서로 배타적인 문자 스크립트(한글/라틴/가나/태국 등) 또는 더 높은 confidence**
 *     를 가진 결과만 채택한다. 발화 턴당 최종 결과는 하나만 전달한다.
 *     · sl == tl 이거나 한쪽이 Deepgram 미지원이면 안전하게 단일 스트림으로 동작한다.
 *   · v228: langFor 가 Nova-3 공식 30여 개국어를 모두 명시 매핑하고, 미지원 언어는 isSupported=false / multi.
 *   · v230: 🎧 이어폰 모드 문장 절단·오인식 수정
 *     - 게이트가 닫혀 있던 직전 300ms(15프레임)를 **프리롤 링버퍼**에 모아 두었다가 게이트가 열리는 순간 먼저 전송
 *     - 게이트가 닫혀 있어도 **무음(0) PCM** 을 흘려보내 Deepgram 오디오 클럭이 끊기지 않게
 *     - 말이 잦아들어도 **600ms 행오버** 동안 게이트를 열어 두어 어미·자음이 안 잘리게
 *     - 이어폰 모드 endpointing 은 v233 부터 최소 1,300ms · 기본 1,600ms (MAX 2,500ms) — 말 끝을 1.6초까지 기다려
 *       "말을 잠시라도 쉬면 바로 마이크가 끊기는" 문제를 막는다 (TTS 뒤 마이크 재개 속도는 250ms 로 빠르게 유지)
 *     - 이어폰 모드에서 블루투스 이어폰 마이크(SCO)가 연결돼 있으면 SCO 대기 + preferBluetoothInput + gain 적용
 *     - 듀얼 스트림 승자 판정 보강: 스크립트 일치를 강하게 우선하고, 1~2글자/단어의 저신뢰(<0.55) 환각 조각은
 *       다른 스트림의 정상 문장에 진다
 *
 *   · 연결: OkHttp WebSocket · Authorization: Token <key> · nova-3 · linear16 16kHz mono
 *     · interim_results=true → 중간 결과(!is_final)는 onPartial → 화면 srPartial 미리보기
 *     · punctuate=true · smart_format=<ko면 false 그 외 true> · endpointing=<대기속도> · vad_events=true
 *   · 최종 발화(speech_final / Finalize 뒤 is_final) → onResult → 화면 srFinal
 *   · 연결 실패·타임아웃·인증 오류 → onError → MainActivity 가 조용히 구글 인식기로 폴백
 *   · 녹음 라우팅·무음 판정은 v201 와 같은 규칙:
 *       음량(스트림 볼륨)은 절대 건드리지 않고 · 오디오 포커스도 잡지 않는다
 *       통화 모드 오디오 상수도 이 파일에서는 쓰지 않는다 (이어폰일 때는 밖에서 VOICE_COMMUNICATION 소스만 쓴다)
 *
 * 페이지(index.html)의 webkitSpeechRecognition 흉내 계약에 맞춰 "한 번 시작 = 한 문장":
 *   시작 → (앱이 srStart) · 중간 미리보기 → srPartial · 결과 → onResult(srFinal) · 끝 → onEnd
 */
class DeepgramSpeech(private val context: Context) {

    /** v278 🇰🇷 마지막 인식 문장의 말 끝 억양 — "rising" / "falling" / "flat" (MainActivity 가 srPitch 로 넘긴다) */
    @Volatile var lastPitchDir: String = "flat"
    /** v326 🔎 마지막 문장이 끊긴 경로 — "server"(서버 speech_final) · "local"(로컬 침묵 break) · "stop"(stop 요청) · "max"(최대 길이) · "nospeech" · "idle10s"
     *  MainActivity 가 srFinal{why, info} 로 화면에 넘겨 진단 칩 cut= 에 표시한다 */
    @Volatile var lastCutWhy: String = ""
    /** v326 🔎 끊김 근거 한 줄 — "silenceBreakMs=… dgQuietFor=… endpointed=… finalized=… elapsed=…ms voicedGap=…ms" */
    @Volatile var lastCutInfo: String = ""

    interface Callback {
        /** v204: 중간 결과 미리보기 (!is_final) — 화면은 srPartial 로 받는다 */
        fun onPartial(text: String)
        fun onResult(text: String)
        fun onNoSpeech()
        fun onError(code: String, message: String)
        fun onEnd()
        /** v239 🔄 자동 감도 프리셋 — 워밍업 동안 잰 주변 소음 평균(db) · 한 듣기 턴에 한 번 (기본 구현은 아무 일도 안 함) */
        fun onAmbient(db: Double) {}
        /** v241 🎧 이어폰 마이크(SCO)로 3초 동안 소리가 안 들어옴 — 폰 본체 마이크로 바꾸고 화면에 알린다 (기본 구현은 아무 일도 안 함) */
        fun onScoSilent() {}
        /** v242 🎚️ 지금 마이크 소리(db) 실시간 — 약 10번/초, 이어폰 설정 시트의 dB 표시용 (기본 구현은 아무 일도 안 함)
         *  v244 🎧📱 src = 지금 듣는 마이크 — "sco"(이어폰 마이크) / "phone"(폰 본체 마이크) */
        fun onLevelDb(db: Double, src: String) {}
        /** v244 🎧📱 지금 듣는 마이크가 바뀌었을 때 — 세션 시작("sco" / "phone") · SCO 무음 폴백 뒤("phone") (기본 구현은 아무 일도 안 함) */
        fun onMicSource(src: String) {}
        /** v246 🎧 실제 입력 장치 — AudioRecord.getRoutedDevice() 의 productName · type (TYPE_BLUETOOTH_SCO=7 · TYPE_BUILTIN_MIC=15) · null 이면 name="" type=-1 (기본 구현은 아무 일도 안 함) */
        fun onInputDevice(name: String, type: Int) {}
        /** v243 📵 이어폰 마이크만 사용 ON — 3초 무음이어도 폰 마이크로 넘어가지 않고 SCO 로 계속 듣는다 (기본 구현은 아무 일도 안 함) */
        fun onScoSilentBlocked() {}
        /** v245 🎧 이어폰 마이크 상태 알림 — "S1" = 📵 이어폰 마이크만 사용 중인데 SCO 라우팅을 열지 못해 폰 마이크로도 듣지 않는다 (기본 구현은 아무 일도 안 함) */
        fun onMicStatus(code: String) {}
        /** v248 🎧 유지하던 이어폰 마이크(SCO) 세션이 약 4초 동안 프레임을 하나도 받지 못했다 — MainActivity 가 SCO 라우팅을 force 로 풀고
         *  다음 듣기 턴에 처음부터(setCommunicationDevice) 다시 열게 한다 (기본 구현은 아무 일도 안 함) */
        fun onScoStale() {}
        /** v251 ⚠️ 확신도 낮은 단어 — 최종 결과.onResult 직전에 낱말별 confidence < LOW_CONF_THRESHOLD(0.70) 인 단어들을 넘긴다
         *  (예: ["감삼각", "누계약"] · 낮은 단어가 없으면 부르지 않는다 · 기본 구현은 아무 일도 안 함) */
        fun onConfidence(lowWords: List<String>) {}
        /** v278 🇰🇷 말 끝 억양 — onResult 직전에 "rising" / "falling" / "flat" (기본 구현은 아무 일도 안 함) */
        fun onPitch(dir: String) {}
        /** v318 🎧 6초 무음 자동 대기 (v379) — 세션 안에서 마지막 발화·인식 결과 이후 10초 조용하면 불린다 (기본 구현은 아무 일도 안 함) */
        fun onSilencePause() {}
        /** v336 🎙 Deepgram 서버 VAD(SpeechStarted) — 말이 시작된 순간 화면에 알린다 (기본 구현은 아무 일도 안 함) */
        fun onSpeechStart() {}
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
        /** v318 🎧 6초 무음 자동 대기 (v379) — 마지막 발화·인식 결과 이후 이만큼 조용하면 onSilencePause 로 알린다 */
        const val SILENCE_PAUSE_MS = 6_000L   /* v379: 10초 → 6초 (v318 PAUSE_SILENCE_MS 와 동일) */
        /** 시작 직후 이만큼은 방 소음만 재는 워밍업 */
        private const val WARMUP_MS = 220L
        /** v135 규칙 그대로: 이어폰(SCO) 링크가 실제로 열릴 때까지 녹음을 붙잡지 않는다 */
        private const val BT_LINK_WAIT_MS = 600L
        /** v241→v242 🎧 이어폰 마이크(SCO) 무음 감시 — 벽시계로 이만큼 지나도 소리(db > SCO_HEARD_DB)가 한 번도 안 들어오면 폰 본체 마이크로 전환 */
        private const val BT_SILENCE_CHECK_MS = 3_000L
        /** v242: SCO 첫 소스(VOICE_COMMUNICATION)에서 이만큼 소리가 없으면 MIC 소스로 한 번 더 시도 */
        private const val SCO_SOURCE_RETRY_MS = 1_200L
        /** v245: SCO 가 열려 있는데 프레임이 하나도 안 들어올 때 — 이만큼 지나면 AudioRecord 를 한 번 닫았다 다시 연다 (SCO 링크 자극) */
        private const val SCO_REOPEN_MS = 1_800L
        /** v248 🎧 유지 세션이 낡았는지 보는 기준 — SCO 경로인데 이만큼(4초) 프레임이 하나도 안 들어오면 세션을 끝내고 라우팅을 처음부터 다시 연다
         *   · v247 에서 턴 사이에 SCO 를 유지한 뒤 다음 턴이 0프레임으로 멈춰 「— (소리가 안 들어와요)」에서 영영 안 넘어가던 회귀 수정 */
        private const val SCO_STALE_MS = 4_000L
        /** v242: SCO 입력에서 이보다 큰 소리가 들어오면 '들렸다'로 본다 (0-무음은 -90dB) */
        private const val SCO_HEARD_DB = -70.0
        /** v242: 화면 dB 표시(onLevelDb) 를 보내는 간격 — 약 10번/초 */
        private const val LEVEL_EMIT_INTERVAL_MS = 100L
        /** v246: 실제 입력 장치(onInputDevice · routedDevice) 를 다시 읽어 보내는 간격 — 0.5초 */
        private const val ROUTED_DEVICE_MS = 500L
        /** v242: SCO 입력은 논블로킹 read — 데이터가 없으면 이만큼 쉬었다 다시 읽는다 */
        private const val SCO_READ_IDLE_MS = 10L
        /** v241: SCO 이어폰 마이크는 작게 들어오므로 최소 이만큼 증폭해서 쓴다 */
        private const val SCO_GAIN_MIN = 2.4f
        /** v243: 소음 바닥보다 이만큼(dB) 큰 프레임만 '말소리(heard)' 로 본다 — -70~-50dB 잡음 바닥에 속지 않게 (3초 무음 폴백 판정) */
        private const val SCO_AGC_SPEECH_MARGIN_DB = 12.0
        /** v243: 소음 바닥(scoNoiseDb) 추적 상승률 — scoHeardNow 판정용. v256 부터 SCO 자동 증폭(AGC) 게인은 쓰지 않는다(영구 끔) */
        private const val SCO_AGC_NOISE_RISE = 0.01
        private const val NOISE_FLOOR_MAX_DB = -50.0
        private const val NOISE_CLAMP_UNTIL_MS = WARMUP_MS + 1500L
        private const val MIN_VOICED_MS = 180
        /** v235: 일반 모드(수동·🔒 켜놓기·자동 대화) 최소 발화 음량 — v234 의 -44dB 는 TV·옆방 소리까지 말로 봤다 */
        private const val VOICED_DB = -40.0
        private const val NOISE_MARGIN_DB = 10.0
        private const val VOICED_RUN_FRAMES = 3
        private const val PEAK_MARGIN_DB = 16.0
        private const val NOISE_RISE_MAX_DB = 6.0
        /** v234: 일반 모드(자동 대화·수동 마이크) 블루투스 마이크 게인 — v146 그대로 2.0배 */
        private const val BT_GAIN = 2.0f
        /** v326 🎛️ 폰 마이크 기본값 — 자동 대화(자동 모드)·이어폰 모드(📱 폰 마이크) 공통, 테스트 튜닝 패널(v326-tune-panel.js)로 바로 바뀐다
         *  · v330: 옛 v256 기본값 복원 — 증폭 1.8배 · 말 끝 대기 1,300ms
         *  · v332: 조기 확정 완화(준 님 08:00 확정) — 증폭 3.2배 · 문턱 -46dB · 말 끝 대기 1,000ms */
        private const val EAR_GAIN_DEFAULT = 3.2f
        private const val EAR_GAIN_MIN = 1.0f
        private const val EAR_GAIN_MAX = 3.5f
        /** v326 🎛️ 소음 차단 문턱 기본 — v330: -42dB · v332: -46dB (조기 컷 완화 · 준 님 확정)
         *  (범위 -56~-26dB · 2dB 단위 슬라이더 · 자동 대화·이어폰 공통) */
        private const val EAR_FLOOR_DB_DEFAULT = -46.0
        private const val EAR_FLOOR_DB_MIN = -56.0
        private const val EAR_FLOOR_DB_MAX = -26.0
        /** v237 🎛️ 말 끝 대기 시간(Deepgram endpointing + 로컬 침묵 판정) — 폰 마이크 기본 1,000ms (v332: 1,300→1,000) · 범위 700~2,000ms */
        private const val EAR_ENDPOINT_DEFAULT_MS = 1000
        private const val EAR_ENDPOINT_MIN_MS = 700
        private const val EAR_ENDPOINT_MAX_MS = 2000
        /** v256 👖 주머니 모드(이어폰 마이크 SCO = btInput) 전용 고정값 — 준 실측(2026-12-20 03:41 · 자동 증폭 끄고 테스트):
         *  증폭 1.0x · 소음 차단 문턱 -26dB · 말 끝 대기 700ms (소음 차단 켜기 · SCO 자동 증폭 끄기는 고정)
         *  폰 마이크(이어폰 모드 기본)는 위의 기존 값(1.8x · -42dB · 1,300ms) 그대로다 */
        private const val SCO_FIXED_GAIN = 1.0f
        private const val SCO_FIXED_FLOOR_DB = -26.0
        private const val SCO_FIXED_ENDPOINT_MS = 700
        /** v248 🔒 켜놓기 전용 대기시간 — v254 부터 1,300ms 고정 (준 요청 2026-12-20 04:07 "그냥 1.3초로 줄여봐줄래? 버튼 없애버리고") */
        const val KEEP_ENDPOINT_MIN_MS = 500L
        const val KEEP_ENDPOINT_MAX_MS = 2500L
        const val KEEP_ENDPOINT_DEFAULT_MS = 1300
        private const val BT_VAD_SCALE = 0.65f
        /** v232 🎧 이어폰·블루투스 마이크용 완화 기준 — 부드러운/작은 음성을 소음으로 오판해 버리지 않게 */
        private const val EAR_VOICED_DB = -54.0
        private const val EAR_PEAK_MARGIN_DB = 8.0
        /** v232 🎧 소프트웨어 0-무음 게이트 비활성화 — 실제 PCM 을 그대로 Deepgram 으로 보낸다
         *  (VOICE_COMMUNICATION + NoiseSuppressor/AEC 가 이미 배경 소음을 줄이고, Deepgram Nova-3 의
         *   신경망 VAD 가 작은 음절도 놓치지 않게 한다. 예전에는 게이트가 닫히면 0 PCM 을 보내
         *   부드러운 이어폰 음성이 잘려 무반응·부분 인식이 잦았다) */
        /** v234: 일반 자동 대화 모드·수동 마이크의 소프트웨어 노이즈 게이트 기본값 — v326: 자동 대화도 테스트 튜닝(earGateOn)을 따르므로 기본값으로만 남긴다 */
        private const val NOISE_GATE_ENABLED = true
        /** v326 🎛️ 자동 대화(폰 마이크) 게이트 문턱 — v235~v315 의 '소음 바닥 + 마진(12dB) / 절대 최소 -38dB' 를 없애고
         *  이어폰과 같은 튜닝 문턱(earFloorDb · 기본 -42dB) 하나만 쓴다 */
        /** v234: 일반 자동 대화 모드·수동 마이크의 최소 말 끝 대기 — v325: 1500 → 1000ms (준 확정 번역 대기 1.0초 · 이어폰은 별도 1,300~2,500ms) */
        const val NORMAL_MIN_ENDPOINTING_MS = 1000L
        /** v226: 두 스트림 후보의 confidence 차이가 이보다 크면 높은 쪽을 고른다 */
        private const val CONFIDENCE_MARGIN = 0.05
        /** v251 ⚠️ 단어 확신도(Deepgram words[].confidence)가 이보다 낮으면 「틀렸을 수 있어요」로 표시한다 — v254: 0.70 → 0.60 (경고 남발 줄임) */
        const val LOW_CONF_THRESHOLD = 0.60
        /** v251 ⚠️ 한 문장에서 표시할 최대 단어 수 — v254: 6 → 3 (한 문장에 6개씩 뜨던 것 줄임) */
        const val LOW_CONF_MAX_WORDS = 3
        /** v230: 이보다 낮은 confidence 의 1~2글자/단어 조각은 환각성으로 본다 */
        private const val LOW_CONF_HALLUCINATION = 0.55
        /** v230: 게이트가 닫혀 있는 동안 모아 두는 프리롤 링버퍼 — 15프레임 × 20ms = 300ms */
        private const val PREROLL_FRAMES = 15
        /** v230: 프리롤 링버퍼가 담는 시간(ms) — v232 부터는 게이트를 쓰지 않아 참고용으로만 남긴다 */
        private const val PREROLL_MS = PREROLL_FRAMES * 20
        /** v230: 게이트가 열린 뒤 말이 잦아들어도 어미·자음이 잘리지 않게 더 열어 두는 행오버(ms) */
        private const val GATE_HANGOVER_MS = 600L
        /** v230: 이어폰 모드 endpointing 최소값 — v233: 950 → 1300ms (잠깐 숨 고를 때 중간 절단 방지) */
        private const val EARPHONE_MIN_ENDPOINTING_MS = 1300L
        /** v230: 이어폰 모드 endpointing 기본값 — v233: 1050 → 1600ms (말을 잠시 쉬어도 바로 끊기지 않게) */
        private const val EARPHONE_DEFAULT_ENDPOINTING_MS = 1600L

        /** v204: 실시간 스트리밍 WebSocket 엔드포인트 (v201 의 HTTPS POST 를 대신한다) */
        const val WS_ENDPOINT = "wss://api.deepgram.com/v1/listen"
        const val MODEL = "nova-3"
        private const val CONNECT_TIMEOUT_MS = 5000    // v230: 듀얼 스트림 동시 핸드셰이크를 넉넉히 기다린다 (≥ 4500ms)
        private const val WRITE_TIMEOUT_MS = 8000
        /** v204: Finalize 뒤 최종 is_final 을 기다리는 상한 (그 안에 안 오면 지금까지 받은 것으로 마무리) */
        private const val FINALIZE_WAIT_MS = 1200
        /** v204: 서버 endpointing(말 끝 판정) — 화면 대기속도(silenceMs)를 그대로 넘긴다 */
        private const val MIN_ENDPOINTING_MS = 300L
        /** v230: 이어폰 모드 1,450ms 기본을 받도록 상한을 2,500ms 로 올린다 */
        private const val MAX_ENDPOINTING_MS = 2500L
        /** v204: 핸드셰이크가 끝나기 전까지 모아 두는 오디오 상한 (5초) */
        private const val MAX_PENDING_BYTES = SAMPLE_RATE * 2 * 5
        private const val USER_AGENT = "JuneBee/1.0.4 (Android)"
        /* v337 ⚡ 대화 중 선연결 유지(warm) — 3초마다 KeepAlive 텍스트 프레임만 보내 연결을 지키고 · 60초 지나면 자동으로 닫는다 (과금 방어) */
        private const val WARM_PING_MS = 3_000L
        private const val WARM_TTL_MS = 60_000L
        private const val WARM_MAX = 3
        private const val WARM_KEEPALIVE = "{\"type\":\"KeepAlive\"}"

        /**
         * v228: Deepgram Nova-3 가 공식 지원하는 30여 개국어 (화면의 v228EarSupported 와 같은 목록).
         *   ko, en, ja, zh-CN, zh-TW, th, vi, es, fr, de, it, pt, ru, id, ms, hi, nl, tr, pl,
         *   sv, da, no, fi, uk, cs, el, ro, hu, bg, sk, hr, lt, lv, et
         *   그 외(km 캄보디아·lo 라오·mn 몽골·my 미얀마·ne 네팔·si 스리랑카·ar 아랍·fa 페르시아 등)는 multi 로 떨어진다.
         */
        val SUPPORTED_LANGS = setOf(
            "ko", "en", "ja", "zh-CN", "zh-TW", "th", "vi", "es", "fr", "de", "it", "pt", "ru",
            "id", "ms", "hi", "nl", "tr", "pl", "sv", "da", "no", "fi", "uk", "cs", "el", "ro",
            "hu", "bg", "sk", "hr", "lt", "lv", "et"
        )

        /** 화면 언어 태그(BCP-47) → 정규화된 Deepgram 코드 (지원하지 않으면 null) — v228 */
        fun supportedCode(langTag: String?): String? {
            val t = (langTag ?: "").trim().lowercase()
            if (t.isEmpty() || t == "auto" || t == "multi") return null
            if (t.startsWith("zh")) {
                val z = if (t.contains("tw") || t.contains("hant") || t.contains("hk")) "zh-TW" else "zh-CN"
                return if (SUPPORTED_LANGS.contains(z)) z else null
            }
            var b = t.split('-', '_')[0]
            if (b == "nb" || b == "nn") b = "no"
            if (b == "iw") b = "he"
            for (code in SUPPORTED_LANGS) { if (code.lowercase() == b) return code }
            return null
        }

        /** v228: 이 언어 태그를 이어폰 양방향 자동 인식(Deepgram Nova-3)이 지원하는가 */
        fun isSupported(langTag: String?): Boolean {
            val t = (langTag ?: "").trim().lowercase()
            if (t.isEmpty() || t == "auto") return true
            return supportedCode(langTag) != null
        }

        /**
         * 화면의 언어 태그(BCP-47)를 Deepgram 언어 코드로 바꾼다.
         *   ko-KR → ko · en-US → en · ja-JP → ja · zh-TW/zh-Hant → zh-TW · zh-CN → zh-CN
         *   th-TH → th · vi-VN → vi · es-ES → es · fr-FR → fr · de-DE → de · pt-BR → pt …
         *   v228: 30여 개국어를 모두 명시 매핑 · 그 밖(자동·미지원) → multi (Nova-3 다국어)
         */
        fun langFor(langTag: String?): String {
            val t = (langTag ?: "").trim().lowercase()
            if (t.isEmpty()) return "multi"
            return supportedCode(langTag) ?: "multi"
        }

        /**
         * v226: 글자가 어떤 문자 스크립트인지 판별한다 (상호 배타적 — 한글/태국/가나/한자/라틴).
         *   두 스트림(예: ko·en)이 같은 한국어 발화에 각각 전혀 다른 결과를 내놓을 때
         *   "이 스트림의 언어가 기대하는 글자인가"를 가리는 데 쓴다.
         */
        fun scriptOf(text: String): String {
            if (text.isEmpty()) return "other"
            for (c in text) {
                if (c in '\uAC00'..'\uD7AF' || c in '\u1100'..'\u11FF' || c in '\u3130'..'\u318F') return "hangul"
                if (c in '\u0E00'..'\u0E7F') return "thai"
                if (c in '\u3040'..'\u30FF' || c in '\u31F0'..'\u31FF' || c in '\uFF66'..'\uFF9F') return "kana"
            }
            for (c in text) {
                if (c in '\u4E00'..'\u9FFF' || c in '\u3400'..'\u4DBF') return "han"
            }
            for (c in text) {
                if (c in '\u0400'..'\u04FF') return "cyrillic"
            }
            for (c in text) {
                if (c in '\u0370'..'\u03FF') return "greek"
            }
            for (c in text) {
                if (c in '\u0900'..'\u097F') return "devanagari"
            }
            for (c in text) {
                if ((c in 'a'..'z') || (c in 'A'..'Z') || c in '\u00C0'..'\u024F' || c in '\u1E00'..'\u1EFF' || c in '\u0100'..'\u017F') return "latin"
            }
            return "other"
        }

        /** v251 ⚠️ 최종 결과 words[]{word, confidence} 중 confidence 가 threshold 미만인 단어만 순서대로 (중복 제거 · 최대 LOW_CONF_MAX_WORDS 개)
         *   Deepgram nova-3 는 낱말마다 confidence 를 준다 — 예: ("감삼각", 0.41) · ("누계약", 0.52) → ["감삼각", "누계약"] */
        fun lowConfWords(words: List<Pair<String, Double>>, threshold: Double = LOW_CONF_THRESHOLD): List<String> {
            val out = ArrayList<String>()
            val seen = HashSet<String>()
            for (p in words) {
                val w = p.first.trim()
                if (w.isEmpty()) continue
                if (p.second >= threshold) continue
                val k = w.lowercase()
                if (!seen.add(k)) continue
                out.add(w)
                if (out.size >= LOW_CONF_MAX_WORDS) break
            }
            return out
        }

        /** v226: 이 글자가 그 Deepgram 언어의 기대 스크립트와 맞는가 (multi·그 외는 제한 없음) */
        fun langMatchesScript(dgLang: String, text: String): Boolean {
            val sc = scriptOf(text)
            if (sc == "other") return false
            return when (dgLang) {
                "ko" -> sc == "hangul"
                "th" -> sc == "thai"
                "ja" -> sc == "kana" || sc == "han"
                "zh-CN", "zh-TW" -> sc == "han"
                "ru", "uk", "bg" -> sc == "cyrillic"
                "el" -> sc == "greek"
                "hi" -> sc == "devanagari"
                "en", "es", "vi" -> sc == "latin"
                "fr", "de", "it", "pt", "id", "ms", "nl", "tr", "pl", "sv", "da", "no",
                "fi", "cs", "ro", "hu", "sk", "hr", "lt", "lv", "et" -> sc == "latin"
                else -> true
            }
        }

        /**
         * v230: 1~2글자/단어 수준의 저신뢰(confidence < 0.55) 환각성 조각인지 판별한다.
         *   이어폰 모드 두 스트림 중 엉뚱한 스트림이 짧게 튀는 단어("예", "그", "the" 등)를 내면
         *   다른 쪽의 정상 문장이 이긴다.
         */
        fun isWeakHallucination(text: String, confidence: Double): Boolean {
            val t = text.trim()
            if (t.isEmpty()) return true
            if (confidence >= LOW_CONF_HALLUCINATION) return false
            val words = t.split(Regex("\\s+")).filter { it.isNotBlank() }
            val letters = t.count { it.isLetterOrDigit() }
            return words.size <= 2 || letters <= 2
        }

        /**
         * v226→v230: 두 스트림 후보(A=0, B=1) 중 더 나은 쪽을 고른다. (없으면 -1)
         *   ① 한쪽만 비어 있지 않으면 그쪽
         *   ② 이 발화의 스크립트가 그 스트림 언어와 맞는 쪽(배타적 스크립트)을 **강하게** 우선
         *   ③ 한쪽이 1~2글자/단어의 저신뢰(<0.55) 환각 조각이면, 다른 쪽 정상 문장을 채택
         *   ④ 둘 다 맞거나 둘 다 안 맞으면 confidence 가 CONFIDENCE_MARGIN 이상 높은 쪽
         *   ⑤ 그래도 비슷하면 더 긴 쪽 (동률이면 A)
         */
        fun pickBetter(
            dgLangA: String, textA: String, confA: Double,
            dgLangB: String, textB: String, confB: Double
        ): Int {
            val aOk = textA.isNotBlank()
            val bOk = textB.isNotBlank()
            if (!aOk && !bOk) return -1
            if (aOk && !bOk) return 0
            if (!aOk && bOk) return 1
            val aMatch = langMatchesScript(dgLangA, textA)
            val bMatch = langMatchesScript(dgLangB, textB)
            if (aMatch && !bMatch) return 0
            if (bMatch && !aMatch) return 1
            val aWeak = isWeakHallucination(textA, confA)
            val bWeak = isWeakHallucination(textB, confB)
            if (aWeak && !bWeak) return 1
            if (bWeak && !aWeak) return 0
            if (confA > confB + CONFIDENCE_MARGIN) return 0
            if (confB > confA + CONFIDENCE_MARGIN) return 1
            return if (textA.length >= textB.length) 0 else 1
        }

        /**
         * v204: 실시간 스트리밍 WebSocket 주소를 만든다.
         *   model=nova-3 · language=.. · encoding=linear16 · sample_rate=16000 · channels=1
         *   interim_results=true · punctuate=true · smart_format=<ko면 false, 그 외 true> · endpointing=<ms> · vad_events=true
         *   endpointing 은 화면 대기속도(ms)를 300~2000ms 안으로 맞춘다 (Deepgram 범위 10~5000ms).
         *   v250 🐛 한국어는 smart_format 을 끈다 — smart_format=true 가 한국어 낱말 「구조」(구조기술자)을
         *     큰 숫자 10000000000000 로 바꿔 버렸다 (준 제보 2026-12-20 02:26: "건축가구 10000000000000 기술사").
         *     구두점(punctuate)은 그대로 켠다. 다른 언어는 smart_format=true 그대로.
         */
        /**
         * v367 🍜 영어 스트림 단어 힌트(keyterm) — 준 제보: 한국어 마이크로는 「라면」을 잘 받아쓰는데
         *   영어(language=en) 스트림에 한국식 발음 「라멘」이라고 말하면 못 알아듣는다.
         *   · Deepgram Nova-3 **Keyterm Prompting** (`keyterm` 쿼리 파라미터 · 반복 = 낱말마다 하나 · 가중치(:0.15)·콤마·세미콜론 금지
         *     · 요청당 500 토큰 한도 · 문서 권장 20~50개 → 40개만 넣는다)
         *     https://developers.deepgram.com/docs/keyterm
         *   · nova-3 에서만 동작(우리 MODEL = nova-3) · 한국어(ko)·다국어(multi) 스트림에는 붙이지 않는다
         *   · 문서 확인(2026-12-26): Nova-3 `language=multi` 는 55개 언어에 한국어(ko)도 포함하지만
         *     이 앱은 한국어·상대 언어를 각각 별도 스트림(ko · en)으로 열기 때문에 기존 배치를 그대로 둔다.
         */
        val KEYTERMS_EN = listOf(
            "ramen", "udon", "soba", "pho", "pad thai", "tom yum", "sushi", "tempura", "takoyaki", "okonomiyaki",
            "bibimbap", "kimchi", "tteokbokki", "bulgogi", "naengmyeon", "samgyeopsal", "galbi", "dakgalbi",
            "dim sum", "xiaolongbao", "hot pot", "jiaozi", "banh mi", "bun cha", "spring roll", "nasi goreng",
            "satay", "rendang", "biryani", "taco", "burrito", "quesadilla", "paella", "tapas", "croissant",
            "gelato", "tiramisu", "matcha", "boba", "massage", "hostel"
        )
        /** v367: 영어(en) 스트림에만 붙는 `&keyterm=…` 쿼리 조각 — 공백은 + 로 인코딩(문서 허용) · 그 밖 언어는 "" */
        fun keytermQuery(dgLang: String): String {
            val l = dgLang.trim().lowercase()
            if (!(l == "en" || l.startsWith("en-") || l.startsWith("en_"))) return ""
            val sb = StringBuilder()
            for (k in KEYTERMS_EN) sb.append("&keyterm=").append(java.net.URLEncoder.encode(k, "UTF-8"))
            return sb.toString()
        }

        fun streamUrl(dgLang: String, endpointingMs: Long): String {
            val ep = endpointingMs.coerceIn(MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)
            val smartFormat = if (dgLang.trim().lowercase().startsWith("ko")) "false" else "true"
            /* v367: 영어 스트림에는 음식·여행 키텀 부스트(keyterm)를 붙인다 — 한국식 「라멘」 → ramen */
            val keyterms = keytermQuery(dgLang)
            return "$WS_ENDPOINT?model=$MODEL&language=$dgLang&encoding=linear16" +
                "&sample_rate=$SAMPLE_RATE&channels=1&interim_results=true" +
                "&punctuate=true&smart_format=$smartFormat&endpointing=$ep&vad_events=true" + keyterms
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

        /** v204: 테스트·검증용 — PCM(Short) → linear16 little-endian 바이트 (WebSocket 바이너리 프레임 내용) */
        fun pcm16Bytes(pcm: ShortArray, length: Int = pcm.size): ByteArray {
            val n = if (length < pcm.size) length else pcm.size
            val out = ByteArray(n * 2)
            for (i in 0 until n) {
                val v = pcm[i].toInt()
                out[i * 2] = (v and 0xFF).toByte()
                out[i * 2 + 1] = ((v shr 8) and 0xFF).toByte()
            }
            return out
        }
    }

    /**
     * v226: Deepgram 스트림 하나의 상태 (한 언어 = WebSocket 하나).
     *   이어폰 모드에서는 sl 용·tl 용 스트림 2개를 동시에 열어 같은 PCM 을 양쪽에 보낸다.
     */
    private class Stream(val dgLang: String) {
        /** v337 ⚡ 지금 이 스트림을 쓰고 있는 세션 — 선연결 재사용 때 새 Session 으로 갈아끼운다 */
        @Volatile var owner: Session? = null
        val pending = ArrayList<ByteArray>()
        var pendingBytes = 0
        @Volatile var ws: WebSocket? = null
        @Volatile var socketOpen = false
        @Volatile var socketClosed = false
        @Volatile var failed = false
        @Volatile var failCode = "deepgram-ws"
        @Volatile var failMessage = ""
        val finalSegments = ArrayList<String>()
        /** v251 ⚠️ 최종(is_final) 결과의 낱말별 확신도 — Deepgram words[]{word, confidence} · 「틀렸을 수 있어요」 표시용 */
        val finalWords = ArrayList<Pair<String, Double>>()
        @Volatile var interimRaw = ""
        @Volatile var preview = ""
        @Volatile var confidence = 0.0
        @Volatile var endpointed = false      // 서버 speech_final 도착 (말 끝 확정)
        @Volatile var finalized = false       // Finalize 요청 뒤 최종 is_final 도착
        @Volatile var delivered = false       // 결과를 이미 넘겼다
    }

    /**
     * 한 번의 듣기 세션 — 오디오 스레드와 OkHttp WebSocket 리더 스레드들이 같이 쓰는 상태.
     *   잠금은 lock 하나로 모으고, 자주 읽는 깃발은 @Volatile 로 둔다.
     */
    private class Session(
        val apiKey: String,
        val langTag: String,
        val callback: Callback,
        val silenceMs: Long,
        val maxMs: Long,
        val earphone: Boolean = false,
        val noiseGate: Boolean = false,
        val keepMode: Boolean = false
    ) {
        /** v221: AudioRecord 오디오 세션에 건 소음 억제·에코 제거 효과 (기기 미지원이면 null) */
        var ns: NoiseSuppressor? = null
        var aec: AcousticEchoCanceler? = null
        val lock = Any()
        /** v226: 이번 듣기의 Deepgram 스트림들 (보통 1개, 이어폰 듀얼이면 2개) */
        var streams: List<Stream> = emptyList()
        @Volatile var closeRequested = false
        @Volatile var stopRequested = false
        @Volatile var cancelled = false
        /** v226: 마지막으로 화면에 보낸 중간 미리보기 (두 스트림이 같은 글자를 겹쳐 보내지 않게) */
        @Volatile var lastPartial = ""
        /** v254 🐛 말하는 도중 끊김 방지 — 마지막으로 Deepgram 에서 글자(interim·final)가 온 벽시계 시각(SystemClock.uptimeMillis).
         *  이게 silenceBreakMs 안이면 아직 Deepgram 이 듣고 있다는 뜻 → 로컬 voicedFrame 침묵으로 세션을 끊지 않는다 */
        @Volatile var lastResultAtMs = 0L
        /** v318 🎧 6초 무음 자동 대기 (v379) — 세션이 10초 무음으로 멈췄다 (종료 분기에서 onSilencePause) */
        @Volatile var silencePaused = false

        fun anyOpen(): Boolean = synchronized(lock) { streams.any { it.socketOpen } }
        fun allFailed(): Boolean = synchronized(lock) { streams.isNotEmpty() && streams.all { it.failed } }
        fun anyEndpointed(): Boolean = synchronized(lock) { streams.any { it.endpointed } }
        fun anyFinalized(): Boolean = synchronized(lock) { streams.any { it.finalized } }
        fun allDone(): Boolean = synchronized(lock) {
            streams.all { it.endpointed || it.finalized || it.socketClosed || it.failed }
        }
        fun firstFailCode(): String = synchronized(lock) {
            streams.firstOrNull { it.failed }?.failCode ?: "deepgram-ws"
        }
        fun firstFailMessage(): String = synchronized(lock) {
            streams.firstOrNull { it.failed }?.failMessage ?: ""
        }
    }

    @Volatile private var session: Session? = null
    private var record: AudioRecord? = null
    private var worker: Thread? = null

    /** v221 🎧 이어폰 모드 PRO — 켜진 동안 VOICE_COMMUNICATION 소스 · NoiseSuppressor/AEC · 소음 게이트 · 듀얼 스트림 */
    @Volatile private var earphoneMode = false
    @Volatile private var earphoneNoise = false
    /** v226: 이어폰 모드에서 동시에 들을 두 언어 (화면의 sl·tl — 예: ko, en) */
    @Volatile private var earphoneSl = ""
    @Volatile private var earphoneTl = ""
    /** v230: 이어폰 모드에서 블루투스 이어폰 마이크(SCO)로 듣는 중인지 — MainActivity.acquireBluetoothMic 이 알려 준다 */
    @Volatile private var earphoneBtMic = false
    /** v328 🎧 자동 모드(noSco1 — 폰 마이크 + A2DP) — 통화 소스 대신 MIC + 내장 마이크 고정 (BT 이어폰 SCO 방지) */
    @Volatile private var noScoMode = false
    fun setNoScoMode(on: Boolean) { noScoMode = on }

    /* v237 🎛️ 테스트 튜닝값 — v326 부터 이어폰 모드(📱 폰 마이크) 와 자동 대화 모드(폰 마이크) 게이트·증폭에 함께 쓴다 (v330 기본 1.8x · -42dB · 게이트 ON · 1,300ms).
       👖 주머니 모드(이어폰 마이크 SCO)는 아래 SCO_FIXED_* 고정값을 따로 쓴다 */
    @Volatile private var earGain = EAR_GAIN_DEFAULT
    @Volatile private var earGateOn = NOISE_GATE_ENABLED
    @Volatile private var earFloorDb = EAR_FLOOR_DB_DEFAULT
    @Volatile private var earEndpointMs = EAR_ENDPOINT_DEFAULT_MS
    /* v332 🔇 자체 에코 차단 — TTS 읽는 동안·직후 꼬리 구간에는 PCM 을 Deepgram 으로 보내지 않고 0-무음만 흘린다 */
    @Volatile private var ttsSuppressOn = false
    @Volatile private var ttsSuppressUntil = 0L
    fun setTtsSuppress(on: Boolean, tailMs: Long = 0L) {
        ttsSuppressOn = on
        ttsSuppressUntil = if (on) 0L else SystemClock.uptimeMillis() + tailMs.coerceAtLeast(0L)
    }
    private fun ttsSuppressedNow(): Boolean = ttsSuppressOn || SystemClock.uptimeMillis() < ttsSuppressUntil

    /** v237 🎛️ 테스트 튜닝값 설정 — v326: 이어폰·자동 대화 공통 · 범위 밖 값은 안전하게 잘라 저장한다 */
    fun setEarphoneTune(gain: Double, gateOn: Boolean, floorDb: Double, endpointMs: Int) {
        earGain = gain.toFloat().coerceIn(EAR_GAIN_MIN, EAR_GAIN_MAX)
        earGateOn = gateOn
        earFloorDb = floorDb.coerceIn(EAR_FLOOR_DB_MIN, EAR_FLOOR_DB_MAX)
        earEndpointMs = endpointMs.coerceIn(EAR_ENDPOINT_MIN_MS, EAR_ENDPOINT_MAX_MS)
    }

    /** v230: 이어폰 마이크(SCO) 사용 여부를 MainActivity 가 넘긴다 */
    fun setEarphoneBtMic(on: Boolean) {
        earphoneBtMic = on
    }

    /** v239 🎧 이어폰 마이크로 듣기 (테스트 · 기본 OFF) — 이어폰 모드에서만 SCO 입력을 되살린다 (setEarphoneBtMic 와 별개) */
    @Volatile private var earBtMicTestOn = false
    fun setEarphoneBtMicTest(on: Boolean) {
        earBtMicTestOn = on
    }

    /** v243 📵 이어폰 마이크만 사용 (기본 OFF) — SCO 가 3초 무음이어도 폰 본체 마이크로 넘어가지 않는다 */
    @Volatile private var earBtOnlyOn = false
    fun setEarphoneBtOnly(on: Boolean) {
        earBtOnlyOn = on
    }

    /* v256 🔇 이어폰 마이크(SCO) 자동 증폭(AGC)은 영구히 끈다 (v254 토글 제거) — 수동 증폭(earGainCfg)·문턱(-26dB 게이트)이 직접 동작.
       소음 바닥(scoNoiseDb)·scoHeardNow 계산은 그대로 두어 3초 무음 폴백이 계속 동작한다 */

    /* v248 🔒 켜놓기 전용 대기시간 (테스트) — 켜놓기(lock) 모드 세션만 1,500ms 최소값을 건너뛴다 (자동 대화 모드는 종전 그대로) */
    @Volatile private var keepListenOn = false
    @Volatile private var keepSilenceMs = KEEP_ENDPOINT_DEFAULT_MS.toInt()
    fun setKeepSilence(on: Boolean, ms: Int) {
        keepListenOn = on
        keepSilenceMs = ms.coerceIn(KEEP_ENDPOINT_MIN_MS.toInt(), KEEP_ENDPOINT_MAX_MS.toInt())
    }

    /** v221: 이어폰 모드(또는 고소음 억제)를 켜고 끈다. MainActivity.setEarphoneMode 가 부른다. */
    fun setEarphoneMode(on: Boolean, noise: Boolean) {
        earphoneMode = on
        earphoneNoise = noise
    }

    /** v226: 이어폰 모드에서 동시에 들을 두 언어를 넘긴다. MainActivity.setEarphoneMode / setEarphoneLangs 가 부른다. */
    fun setEarphoneLangs(sl: String?, tl: String?) {
        earphoneSl = (sl ?: "").trim()
        earphoneTl = (tl ?: "").trim()
    }

    /**
     * v226: 이번 이어폰 듣기에서 열 Deepgram 언어 목록을 고른다.
     *   · 두 언어가 서로 다르고 둘 다 Deepgram 지원(ko/en/ja/zh/th/vi/es)이면 → [sl, tl] 두 개 (듀얼 스트림)
     *   · sl == tl 이거나 한쪽이 미지원(multi)이면 → 지원되는 한 언어로 단일 스트림
     *   · 둘 다 미지원이면 → 화면이 준 langTag(지원 언어면 그것) 아니면 기존 'multi'
     */
    private fun earphoneStreamLangs(langTag: String?): List<String> {
        val a = langFor(earphoneSl)
        val b = langFor(earphoneTl)
        return when {
            a != "multi" && b != "multi" && a != b -> listOf(a, b)
            a != "multi" -> listOf(a)
            b != "multi" -> listOf(b)
            !langTag.isNullOrBlank() && langTag != "multi" -> listOf(langFor(langTag))
            else -> listOf("multi")
        }
    }

    /** v204: OkHttp WebSocket 클라이언트 — 연결 5초 · 읽기 타임아웃 없음(스트리밍) · 쓰기 8초 */
    private val httpClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(CONNECT_TIMEOUT_MS.toLong(), TimeUnit.MILLISECONDS)
            .readTimeout(0, TimeUnit.MILLISECONDS)
            .writeTimeout(WRITE_TIMEOUT_MS.toLong(), TimeUnit.MILLISECONDS)
            .build()
    }

    /** v131 규칙: 워커와 cancel() 이 같은 레코더를 두 번 놓지 않게 한 번만 닫는다 */
    private val closedRecorders = Collections.newSetFromMap(
        WeakHashMap<AudioRecord, Boolean>()
    )

    val isRunning: Boolean get() = worker?.isAlive == true

    /* ================= v337 ⚡ 대화 중 선연결 유지 (warm WebSocket 풀) =================
       · 대화 활성(자동모드·핸즈프리, 대기 아님)이면 턴이 끝나고 TTS 를 읽는 동안에도 WebSocket 을 닫지 않는다
         → 마이크 전송은 멈추고 3초마다 {"type":"KeepAlive"} 텍스트 프레임만 보내 연결을 유지한다 (에코 차단 · 오디오 과금 없음)
       · 다음 턴 start() 는 같은 설정(언어·endpointing·키)의 warm 스트림을 핸드셰이크 없이 그대로 재사용한다
         (자동 대화는 두 언어가 번갈아 나오므로 언어별 warm 스트림을 최대 WARM_MAX 개까지 유지)
       · 대기 모드 진입·모드 종료(setKeepAlive(false)) · 60초 TTL 이면 CloseStream + close 로 즉시 닫는다 (과금 방어)
       · 네트워크 오류·서버 종료로 warm 스트림이 닫히면 다음 턴은 기존처럼 새로 연결한다 (오프라인 폴백 그대로) */
    private class WarmEntry(val key: String, val streams: List<Stream>, val at: Long)

    private val warmLock = Any()
    @Volatile private var keepAliveOn = false
    private val warmPool = ArrayList<WarmEntry>()
    @Volatile private var warmTimer: Thread? = null

    /** v337 JS(MainActivity.setDeepgramKeepAlive · pauseBegin) — 대화 활성(대기 아님)이면 true · 대기/모드 종료면 false → warm 풀 즉시 닫기 */
    fun setKeepAlive(on: Boolean) {
        keepAliveOn = on
        if (!on) releaseWarm()
    }

    private fun closeWarmStreams(list: List<Stream>, why: String) {
        for (st in list) {
            try {
                val ws = st.ws ?: continue
                if (st.socketOpen && !st.socketClosed) ws.send("{\"type\":\"CloseStream\"}")
                ws.close(1000, why)
            } catch (t: Throwable) { }
        }
    }

    /** v337 warm 풀 전체를 즉시 닫는다 — 대기 모드 진입 · 모드 종료 · 앱 이탈 · TTL */
    fun releaseWarm() {
        val list: List<WarmEntry> = synchronized(warmLock) {
            val copy = ArrayList(warmPool)
            warmPool.clear()
            copy
        }
        if (list.isEmpty()) return
        for (e in list) closeWarmStreams(e.streams, "warm-release")
        Log.i(TAG, "v337 warm 풀 닫음 (${list.size}개)")
    }

    private fun warmSignature(s: Session, dgLangs: List<String>, endpointingMs: Long, btInput: Boolean): String {
        return s.apiKey.hashCode().toString() + "|" + dgLangs.joinToString("+") + "|" + endpointingMs + "|" +
            s.earphone + "|" + s.noiseGate + "|" + btInput + "|" + earGain + "|" + earGateOn + "|" + earFloorDb + "|" + earEndpointMs + "|" + noScoMode
    }

    /** v337 턴이 끝난 스트림을 warm 풀에 넣는다 — keepAliveOn 이 false 이거나 닫힌 스트림이면 false (= 기존처럼 닫기) */
    private fun parkWarm(s: Session, sig: String, streams: List<Stream>): Boolean {
        if (streams.isEmpty()) return false
        for (st in streams) {
            if (!st.socketOpen || st.socketClosed || st.failed || st.ws == null) return false
        }
        val drop = ArrayList<List<Stream>>()
        synchronized(warmLock) {
            if (!keepAliveOn) return false
            val it = warmPool.iterator()
            while (it.hasNext()) {
                val e = it.next()
                if (e.key == sig) { drop.add(e.streams); it.remove() }
            }
            while (warmPool.size >= WARM_MAX) drop.add(warmPool.removeAt(0).streams)
            warmPool.add(WarmEntry(sig, streams, SystemClock.uptimeMillis()))
        }
        for (l in drop) closeWarmStreams(l, "warm-replace")
        synchronized(s.lock) {
            for (st in streams) st.delivered = true
            s.closeRequested = true
        }
        if (session === s) session = null   /* 다음 start() 의 cancel() 이 warm 소켓을 끊지 않게 */
        Log.i(TAG, "v337 선연결 유지(KeepAlive) — 다음 턴 재사용 대기 (${streams.size}개)")
        startWarmTimer()
        return true
    }

    /** v337 같은 설정의 warm 스트림을 꺼내 온다 — 없거나 닫혔으면 null (기존처럼 새로 연결) */
    private fun takeWarm(sig: String, dgLangs: List<String>): List<Stream>? {
        val hit: WarmEntry? = synchronized(warmLock) {
            val h = warmPool.firstOrNull { it.key == sig }
            if (h != null) warmPool.remove(h)
            h
        }
        val e = hit ?: return null
        var ok = e.streams.size == dgLangs.size
        if (ok) {
            for (i in e.streams.indices) {
                val st = e.streams[i]
                if (st.dgLang != dgLangs[i] || !st.socketOpen || st.socketClosed || st.failed || st.ws == null) { ok = false; break }
            }
        }
        if (!ok) { closeWarmStreams(e.streams, "warm-stale"); return null }
        return e.streams
    }

    /** v337 warm 타이머 — 3초마다 KeepAlive 텍스트 프레임 · TTL/닫힘 정리 (warm 풀이 비면 스스로 종료) */
    private fun startWarmTimer() {
        val cur = warmTimer
        if (cur != null && cur.isAlive) return
        val th = Thread({
            while (true) {
                try { Thread.sleep(WARM_PING_MS) } catch (e: InterruptedException) { break }
                val alive = ArrayList<WarmEntry>()
                val expired = ArrayList<List<Stream>>()
                var stop = false
                synchronized(warmLock) {
                    if (warmPool.isEmpty() || !keepAliveOn) stop = true
                    else {
                        val nowU = SystemClock.uptimeMillis()
                        val it = warmPool.iterator()
                        while (it.hasNext()) {
                            val e = it.next()
                            if (nowU - e.at > WARM_TTL_MS) { expired.add(e.streams); it.remove() }
                            else if (e.streams.any { it.socketClosed || it.failed || it.ws == null }) { expired.add(e.streams); it.remove() }
                            else alive.add(e)
                        }
                    }
                }
                for (l in expired) closeWarmStreams(l, "warm-expire")
                /* v338: 종료 직전에 새 warm 항목이 들어왔으면 계속 — parkWarm→startWarmTimer 가 살아 있는 이 스레드를 보고
                   새 스레드를 만들지 않으므로, 여기서 바로 break 하면 새 항목의 KeepAlive 가 끊긠다 */
                if (stop || alive.isEmpty()) {
                    val again = synchronized(warmLock) { warmPool.isNotEmpty() && keepAliveOn }
                    if (!again) break
                    continue
                }
                for (e in alive) {
                    for (st in e.streams) {
                        try { if (st.socketOpen && !st.socketClosed && !st.failed) st.ws?.send(WARM_KEEPALIVE) } catch (t: Throwable) { }
                    }
                }
            }
        }, "deepgram-warm")
        th.isDaemon = true
        warmTimer = th
        try { th.start() } catch (t: Throwable) { }
    }

    /** v230: 지금 블루투스 이어폰 입력 장치(SCO·BLE 헤드셋)가 붙어 있는지 (AudioManager 기준) */
    private fun hasBluetoothInputDevice(): Boolean {
        return try {
            val am = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
            val ins = am.getDevices(AudioManager.GET_DEVICES_INPUTS)
            ins.any {
                it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                    (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
                        it.type == AudioDeviceInfo.TYPE_BLE_HEADSET)
            }
        } catch (t: Throwable) {
            false
        }
    }

    /**
     * v241 🎧 지금 이어폰 통화 장치(SCO·BLE)가 실제로 열려 있는지 (AudioManager 기준)
     *   · v235: SCO 는 쓰지 않는다 (수동·🔒 켜놓기·자동 대화·이어폰 기본 — 폰 본체 마이크만)
     *   · v239 🎧 이어폰 마이크로 듣기 (테스트 · 기본 OFF): s.earphone && earBtMicTestOn 일 때만 SCO 입력 경로
     *   · v241 🐛 이어폰 모드 + 테스트 토글이어도, 통신 장치가 이어폰으로 실제로 열려 있을 때만 true.
     *          예전에는 hasBluetoothInputDevice() 만으로 SCO 라고 판단해서 — 라우팅이 실패해도 VOICE_COMMUNICATION + BT 입력 지정으로
     *          무음만 잡았다. 라우팅이 안 됐으면 폰 본체 마이크로 듣는다.
     */
    private fun useBluetoothInput(s: Session): Boolean {
        if (!(s.earphone && earBtMicTestOn)) return false
        val am = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
        /* v244 🎧 통신 장치(communicationDevice) 판정 — 어떤 기기는 SCO 가 열려 있는데도 null/다른 형식으로 나온다
           (준 실기기 v243: 이어폰 마이크로 듣기 · 이어폰 마이크만 사용 ON 인데 dB 가 -80~-82 = 폰 마이크 수준 → AGC 가 안 돌았다)
           → MainActivity.acquireBluetoothMic 이 SCO 라우팅에 성공하면 setEarphoneBtMic(true) 로 earphoneBtMic 을 켠다.
             통신 장치 판정이 false 여도 earphoneBtMic=true 면 SCO 로 본다. 어느 근거로 골랐는지 로그로 남긴다. */
        var comm = false
        try {
            comm = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                val cur = am.communicationDevice
                cur != null && (cur.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                    cur.type == AudioDeviceInfo.TYPE_BLE_HEADSET)
            } else {
                @Suppress("DEPRECATION")
                am.isBluetoothScoOn
            }
        } catch (t: Throwable) {
            comm = false
        }
        val flag = earphoneBtMic
        if (!comm && flag) Log.i(TAG, "v244 useBluetoothInput: communicationDevice 판정 false · earphoneBtMic=true → SCO 로 진행")
        if (comm && !flag) Log.i(TAG, "v244 useBluetoothInput: communicationDevice 판정 true · earphoneBtMic=false → SCO 로 진행")
        return comm || flag
    }

    /**
     * 한 문장 듣는다.
     * @param apiKey   Deepgram 키 (사용자가 넣은 키 → BuildConfig 순서로 고른 값)
     * @param langTag  화면의 언어 태그 (ko-KR 등)
     * @param silenceMs 말이 끝난 뒤 조용해야 하는 시간 (서버 endpointing 으로도 넘긴다)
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
        val s = Session(apiKey.trim(), langTag, callback, silenceMs.toLong(), maxMs,
            earphone = earphoneMode, noiseGate = earphoneMode && earphoneNoise,
            keepMode = keepListenOn && !earphoneMode)
        session = s
        worker = Thread({
            runSession(s)
        }, "deepgram-listen").also { it.start() }
    }

    /** 말이 끝나기를 기다리지 않고 지금까지 들은 것으로 인식한다 (누르고 말하기에서 손을 뗄 때). */
    fun stop() {
        session?.stopRequested = true
    }

    /** 듣던 것을 버린다 (결과 없음). */
    fun cancel() {
        val s = session
        session = null
        if (s != null) {
            s.cancelled = true
            s.stopRequested = true
            synchronized(s.lock) {
                for (st in s.streams) {
                    try {
                        st.ws?.cancel()
                    } catch (t: Throwable) {
                        // 무시
                    }
                }
            }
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

    private fun runSession(s: Session) {
        val callback = s.callback
        if (s.apiKey.isBlank()) {
            callback.onError("deepgram-key", "no_key")
            callback.onEnd()
            return
        }
        // v230: 이어폰 마이크면 SCO 링크가 실제로 열린 뒤에 녹음을 시작한다 (이어폰 모드 + 연결된 블루투스 이어폰 포함)
        val btInput = useBluetoothInput(s)
        /* v244 🎧📱 지금 실제로 어느 마이크로 듣고 있는지 — btInput 으로 시작하고, SCO 3초 무음 폴백(scoFallbackToPhone) 뒤에는 false(폰 마이크) */
        var micOnSco = btInput
        /* v245 📵 이어폰 마이크만 사용 — 이어폰 마이크로 듣기(테스트) 중인데 SCO 라우팅이 안 됐으면(acquire 실패 S1 · 플래그 없음)
           폰 마이크로 몰래 듣지 않는다. 이유(S1)를 알리고 이번 턴은 쉰다 — 화면(이어폰 모드 루프)이 잠시 뒤 다시 시작해 SCO 부터 다시 연다 */
        if (s.earphone && earBtMicTestOn && earBtOnlyOn && !btInput) {
            Log.w(TAG, "v245 이어폰 마이크만 사용 — SCO 라우팅 실패(S1) · 폰 마이크로 듣지 않는다")
            try { callback.onMicStatus("S1") } catch (t: Throwable) { }
            callback.onError("sco-route", "s1")
            callback.onEnd()
            return
        }
        /* v242: SCO 입력 판정 로그 — 이어폰 모드 + 테스트 토글일 때 communicationDevice 가 정말 SCO/BLE 인지 확인 */
        if (s.earphone && earBtMicTestOn) {
            val amLog = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            val commType = try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) amLog?.communicationDevice?.type else null
            } catch (t: Throwable) { null }
            Log.i(TAG, "v242 이어폰 마이크 테스트: btInput=$btInput commDevType=$commType")
            /* v244 🎧 어느 근거로 SCO 를 골랐는지 — communicationDevice(commDevType) · MainActivity SCO 성공(earphoneBtMic) · 결과(btInput) */
            Log.i(TAG, "v244 이어폰 마이크 판정: btInput=$btInput commDevType=$commType earphoneBtMic=$earphoneBtMic earphoneBtOnly=$earBtOnlyOn")
        }
        if (btInput) waitForBluetoothLink(s)
        if (s.cancelled) {
            callback.onEnd()
            return
        }
        var rec: AudioRecord = openRecord(btInput, s) ?: run {
            callback.onError("audio-capture", lastRecordError.ifBlank { "audio_record" })
            callback.onEnd()
            return
        }
        record = rec
        if (btInput) preferBluetoothInput(rec)
        // v221: 이어폰 모드(또는 고소음 억제 ON) — Android NoiseSuppressor + AcousticEchoCanceler (미지원 기기는 안전 무시)
        // v241 🐛 블루투스 이어폰 마이크(SCO) 입력에는 걸지 않는다 — 삼성 일부 기기에서 SCO 입력에 이 효과를 걸면 녹음이 통째로 무음이 된다
        if ((s.earphone || s.noiseGate) && !btInput) enableAudioEffects(rec, s)
        try {
            rec.startRecording()
        } catch (t: Throwable) {
            closeRecorder(rec)
            record = null
            callback.onError("audio-capture", t.message ?: "start_failed")
            callback.onEnd()
            return
        }
        /* v244 🎧📱 세션 시작 — 지금 어느 마이크로 듣는지 화면에 알린다 ("sco" / "phone") */
        try { callback.onMicSource(if (micOnSco) "sco" else "phone") } catch (t: Throwable) { }
        /* v246 🎧 실제 입력 장치 — startRecording 직후 한 번 (SCO 인데 소리가 0 인 이유 찾기) */
        emitInputDevice(callback, rec, "start")
        /* v242 🎧 SCO 무음 감시 기준 시각 — 벽시계(uptimeMillis). 프레임이 아예 안 들어와도 1.2초·3초를 셀 수 있다 */
        val scoStartWall = if (btInput) SystemClock.uptimeMillis() else 0L

        // ==== v204: 실시간 WebSocket 연결 — 오디오를 읽는 동안 핸드셰이크를 같이 진행한다 ====
        //   핸드셰이크가 끝나기 전에 읽은 PCM 은 pending 에 잠깐 모아 두었다가 onOpen 에서 순서대로 흘려보낸다
        // v226: 이어폰 모드는 두 언어(sl·tl)를 각각 별도 스트림으로 연다 (language=multi 제거 — 한국어 미지원)
        val dgLangs: List<String> = if (s.earphone) earphoneStreamLangs(s.langTag) else listOf(langFor(s.langTag))
        /* v256 🎚️ 이어폰 값 — 폰 마이크(이어폰 모드 기본)는 기존 값(1.8x · -42dB · 1,300ms) 그대로,
           이어폰 마이크(SCO = 👖 주머니 모드, btInput) 로 들을 때만 고정값(1.0x · -26dB · 700ms · 소음 차단 ON · 자동 증폭 끄기)을 쓴다
           · v241: SCO 입력은 작게 들어오므로 증폭은 최소 2.4배(SCO_GAIN_MIN)로 올린다 */
        val scoPocket = btInput
        val earGainCfg = if (scoPocket) maxOf(SCO_FIXED_GAIN, SCO_GAIN_MIN) else earGain
        val earGateCfg = if (scoPocket) true else earGateOn
        val earFloorCfg = if (scoPocket) SCO_FIXED_FLOOR_DB else earFloorDb
        val earEndpointCfg = if (scoPocket) SCO_FIXED_ENDPOINT_MS.toLong() else earEndpointMs.toLong()
        // v237 🎛️ 이어폰 모드 endpointing — 700~2,000ms 클램프 (SCO 고정 700ms · 폰 마이크 기본 1,300ms) · 일반 모드는 종전 최소 1,500ms 그대로
        val endpointingMs = if (s.earphone) {
            earEndpointCfg.coerceIn(EAR_ENDPOINT_MIN_MS.toLong(), EAR_ENDPOINT_MAX_MS.toLong())
        } else if (s.keepMode) {
            /* v248 🔒 켜놓기 전용 테스트 대기시간 — 1,500ms 최소값을 건너뛰고 500~2,500ms 그대로 (자동 대화 모드는 아래 그대로) */
            s.silenceMs.coerceIn(KEEP_ENDPOINT_MIN_MS, KEEP_ENDPOINT_MAX_MS)
        } else {
            /* v234: 일반 자동 대화 모드·수동 마이크는 넉넉한 최소 1,500ms — 이어폰의 빠른 설정과 완전히 분리 */
            s.silenceMs.coerceIn(NORMAL_MIN_ENDPOINTING_MS, MAX_ENDPOINTING_MS)
        }
        val silenceBreakMs = if (s.earphone) endpointingMs
            else if (s.keepMode) endpointingMs
            else maxOf(s.silenceMs, NORMAL_MIN_ENDPOINTING_MS)
        /* v337 ⚡ 턴 사이 선연결 재사용 — 같은 설정(언어·endpointing·키)의 warm WebSocket 이 있으면 핸드셰이크 없이 바로 이어 듣는다 */
        val warmSig = warmSignature(s, dgLangs, endpointingMs, btInput)
        val warmHit = takeWarm(warmSig, dgLangs)
        val streams: List<Stream>
        var created = 0
        if (warmHit != null) {
            streams = warmHit
            s.streams = streams
            for (st in streams) {
                synchronized(s.lock) {
                    st.delivered = true
                    st.finalSegments.clear()
                    st.finalWords.clear()
                    st.interimRaw = ""
                    st.preview = ""
                    st.confidence = 0.0
                    st.endpointed = false
                    st.finalized = false
                    st.failed = false
                    st.pending.clear()
                    st.pendingBytes = 0
                    st.owner = s
                    st.delivered = false
                }
                created++
            }
            Log.i(TAG, "v337 선연결 재사용: ${dgLangs.joinToString("+")} (${streams.size}개 · 핸드셰이크 생략)")
        } else {
            streams = dgLangs.map { Stream(it) }
            s.streams = streams
            for (st in streams) {
                val url = streamUrl(st.dgLang, endpointingMs)
                val request = Request.Builder()
                    .url(url)
                    .header("Authorization", "Token ${s.apiKey}")
                    .header("User-Agent", USER_AGENT)
                    .build()
                val ws = try {
                    httpClient.newWebSocket(request, StreamListener(s, st))
                } catch (t: Throwable) {
                    Log.w(TAG, "WebSocket 생성 실패(${st.dgLang}): ${t.message}")
                    streamFail(s, st, "deepgram-ws", t.message ?: "ws_create")
                    null
                }
                if (ws != null) {
                    synchronized(s.lock) {
                        if (s.cancelled) {
                            try {
                                ws.cancel()
                            } catch (t: Throwable) {
                                // 무시
                            }
                        } else {
                            st.ws = ws
                            st.owner = s
                        }
                    }
                    created++
                }
            }
        }
        if (created == 0) {
            Log.w(TAG, "WebSocket 을 하나도 열지 못함 — ${s.firstFailMessage()}")
            closeRecorder(rec)
            if (record === rec) record = null
            if (!s.cancelled) {
                callback.onError(s.firstFailCode(), s.firstFailMessage())
            }
            callback.onEnd()
            return
        }
        val connectStarted = System.currentTimeMillis()
        Log.i(TAG, "실시간 스트리밍 시작: lang=${dgLangs.joinToString("+")} endpointing=${endpointingMs}ms max=${s.maxMs}ms")

        var noiseDb = -62.0
        var noiseSeeded = false
        var warmedUp = false
        /* v239 🔄 자동 감도 프리셋 — 워밍업 동안 원본 db 평균 (조용한 방 ≈ -60~-55 · 시끄러운 길 ≈ -40~-30) */
        var warmupSum = 0.0
        var warmupN = 0
        val btTuned = btInput
        /* v234: 완화 기준(EAR_*)은 이어폰 모드(s.earphone)에만 — 일반 자동 대화 모드·수동 마이크는 v231 이전 그대로 */
        val earTuned = s.earphone
        val marginDb = if (btTuned) NOISE_MARGIN_DB * BT_VAD_SCALE else NOISE_MARGIN_DB
        val peakMarginDb = if (earTuned) EAR_PEAK_MARGIN_DB else (if (btTuned) PEAK_MARGIN_DB * BT_VAD_SCALE else PEAK_MARGIN_DB)
        val voicedDb = if (earTuned) EAR_VOICED_DB else VOICED_DB
        /* v326 🎛️ 소프트웨어 노이즈 게이트 — 이어폰 모드와 자동 대화(폰 마이크) 모두 테스트 튜닝값(earGateOn · 기본 ON)을 따른다.
           👖 주머니 모드(SCO)는 항상 ON(earGateCfg=true) */
        val softGateOn = earGateCfg
        var speechFound = false
        // v230: 게이트가 닫혀 있던 직전 300ms(15프레임) 프리롤 링버퍼 · 게이트 행오버 마감 시각
        val preRoll = ArrayDeque<ByteArray>()
        var gateHoldUntilMs = -1L
        var voicedRun = 0
        var candPeakDb = -90.0
        var peakDb = -90.0
        var lastVoicedMs = 0L
        var voicedMs = 0L
        var elapsedMs = 0L
        var speechNoiseCapDb = -90.0
        var readErrors = 0
        val shorts = ShortArray(FRAME)
        /* v278 🇰🇷 말 끝 억양(피치) — 최근 ~1.4초 PCM 만 링버퍼에 모아 발화 끝 피치를 잰다 */
        val recentPcm = ArrayDeque<ShortArray>()
        var recentSamples = 0
        val recentMaxSamples = SAMPLE_RATE * 14 / 10
        /* v242 🎧 이어폰 마이크(SCO) 무음 감시 — 소리(db > SCO_HEARD_DB)가 한 번이라도 들어왔는지 · 벽시계로 1.2초·3초를 센다 */
        var scoHeard = false
        var scoChecked = !btInput
        var scoRetried = !btInput
        /* v245: SCO 레코더를 한 번 닫았다 다시 열었는지 · 이번 SCO 세션에서 프레임이 한 번이라도 들어왔는지 */
        var scoReopened = !btInput
        var scoGotFrame = false
        var scoStaleDone = !btInput
        var forceRaw = false   // v256: SCO(주머니 모드)도 문턱 게이트를 쓴다 — 3초 무음 폴백(scoFallbackToPhone) 뒤에만 true
        var lastLevelWall = 0L
        /* v318 🎧 6초 무음 자동 대기 (v379) — 마지막 발화·인식 결과 벽시계 (루프 안에서 갱신) */
        var lastActivityWall = SystemClock.uptimeMillis()
        var lastResultSeen = 0L
        /* v246 🎧 실제 입력 장치 마지막 확인 시각 — 0.5초에 한 번 (프레임이 안 들어오는 SCO 대기 중에도) */
        var lastRouteWall = 0L
        /* v243 🎧 이어폰(SCO) 소음 바닥 추정값 — 첫 프레임으로 초기화 · scoHeardNow(3초 무음 폴백) 판정용 (v256: AGC 게인은 끔) */
        var scoNoiseDb = -90.0
        var scoAgcInit = false

        /* v242 🎧 SCO 무음 감시(벽시계 기준) — 블루투스 SCO 입력은 기기에 따라 rec.read 가 영원히 멈추거나
           n=0 만 돌려준다. 그래서 '읽은 프레임 시간(elapsedMs)' 대신 벽시계(uptimeMillis)로 잰다.
             ① 1.2초 동안 소리가 없으면 → 같은 SCO 장치를 MIC 소스로 한 번 더 열어 본다 (삼성 일부 기기 대비)
             ② 3초 동안 소리가 없으면 → 폰 본체 마이크로 갈아끼우고 계속 듣는다 (onScoSilent → 코드 S2)
           SCO 세션은 논블로킹 read 라서 n=0 이 와도 이 검사가 매 바퀴 불린다. */
        fun scoRetryWithMicSource() {
            Log.w(TAG, "v242 이어폰 마이크(SCO) 1.2초 무음 — MIC 소스로 한 번 더 시도")
            val alt = openRecord(true, s, MediaRecorder.AudioSource.MIC)
            if (alt == null) {
                Log.w(TAG, "v242 SCO MIC 소스 레코더 생성 실패 (${lastRecordError})")
                return
            }
            preferBluetoothInput(alt)
            try {
                alt.startRecording()
            } catch (t: Throwable) {
                Log.w(TAG, "v242 SCO MIC 소스 시작 실패: ${t.message}")
                closeRecorder(alt)
                return
            }
            try { rec.stop() } catch (t: Throwable) { }
            closeRecorder(rec)
            rec = alt
            record = alt
            Log.i(TAG, "v242 SCO MIC 소스로 다시 시작")
            emitInputDevice(callback, rec, "micsource")
        }
        /* v245 🎧 SCO 는 열려 있는데 프레임이 영영 안 들어올 때(「연결 중… (마지막 — dB)」) — 같은 SCO 경로로 AudioRecord 를 한 번
           닫았다 다시 열어 SCO 링크를 자극한다 (어떤 기기는 다시 열어야 소리를 보내기 시작한다) */
        fun scoReopenRecord() {
            Log.w(TAG, "v245 이어폰 마이크(SCO) 프레임 0 — AudioRecord 를 닫았다 다시 연다")
            val alt = openRecord(true, s)
            if (alt == null) {
                Log.w(TAG, "v245 SCO 레코더 다시 열기 실패 (${lastRecordError})")
                return
            }
            preferBluetoothInput(alt)
            try {
                alt.startRecording()
            } catch (t: Throwable) {
                Log.w(TAG, "v245 SCO 레코더 다시 열기 시작 실패: ${t.message}")
                closeRecorder(alt)
                return
            }
            try { rec.stop() } catch (t: Throwable) { }
            closeRecorder(rec)
            rec = alt
            record = alt
            Log.i(TAG, "v245 SCO 레코더 다시 열기 완료")
            emitInputDevice(callback, rec, "reopen")
        }
        fun scoFallbackToPhone() {
            Log.w(TAG, "v242 이어폰 마이크(SCO) 3초 무음 — 폰 본체 마이크로 자동 전환")
            // 순서 중요: onScoSilent() 가 MainActivity 에서 통신 장치를 먼저 풀고(MODE_NORMAL) → 그다음 폰 마이크를 연다
            try { callback.onScoSilent() } catch (t: Throwable) { }
            val phoneRec = openRecord(false, s)
            if (phoneRec != null) {
                try { rec.stop() } catch (t: Throwable) { }
                closeRecorder(rec)
                rec = phoneRec
                record = phoneRec
                try {
                    phoneRec.startRecording()
                } catch (t: Throwable) {
                    Log.w(TAG, "v242 폰 마이크 재시작 실패: ${t.message}")
                }
                forceRaw = true
                micOnSco = false
                /* v244 🎧📱 폰 본체 마이크로 바뀌었음을 화면에 알린다 */
                try { callback.onMicSource("phone") } catch (t: Throwable) { }
                emitInputDevice(callback, rec, "phone")
                Log.i(TAG, "v242 폰 본체 마이크로 전환 완료")
            } else {
                Log.w(TAG, "v242 폰 마이크 대체 레코더 생성 실패 (${lastRecordError})")
            }
        }
        fun scoWallClockTick() {
            if (!btInput) return
            val wall = SystemClock.uptimeMillis() - scoStartWall
            if (!scoChecked) {
                if (scoHeard) { scoChecked = true }
                else {
                    /* v245 🎧 SCO 는 열려 있는데 프레임이 하나도 안 들어옴 — 1.8초 뒤 AudioRecord 를 한 번 닫았다 다시 열어 SCO 링크를 자극 */
                    if (wall >= SCO_REOPEN_MS && !scoReopened && !scoGotFrame) {
                        scoReopened = true
                        scoReopenRecord()
                    }
                    if (wall >= SCO_SOURCE_RETRY_MS && !scoRetried) {
                        scoRetried = true
                        scoRetryWithMicSource()
                    }
                    if (wall >= BT_SILENCE_CHECK_MS) {
                        scoChecked = true
                        /* v243 📵 이어폰 마이크만 사용 — 폰 본체 마이크로 갈아끼우지 않고 SCO 로 계속 듣는다 (onScoSilent · 폰 마이크 교체 없음) */
                        if (earBtOnlyOn) {
                            Log.w(TAG, "v243 이어폰 마이크만 사용 — 3초 무음이어도 폰 마이크로 넘어가지 않는다 (SCO 유지)")
                            try { callback.onScoSilentBlocked() } catch (t: Throwable) { }
                        } else {
                            scoFallbackToPhone()
                        }
                    }
                }
            }
            /* v248 🎧 유지하던 SCO 세션이 낡음 — 라우팅은 열려 있다는데 4초 넘게 프레임이 하나도 안 온다.
               v247 은 턴 사이에 SCO 를 유지한 뒤 이런 세션에서 영영 0프레임으로 돌아 「— (소리가 안 들어와요)」에서 멈췄다
               (특히 📵 이어폰 마이크만 사용 ON 이면 폰 폴백도 없어 영원히 안 끝났다) → 세션을 실패로 끝내고 라우팅을 force 로 풀게 알린다 */
            if (!scoStaleDone && micOnSco && !scoGotFrame && wall >= SCO_STALE_MS) {
                scoStaleDone = true
                Log.w(TAG, "v248 이어폰 마이크(SCO) 4초 프레임 0 — 유지 세션 폐기 · 라우팅을 처음부터 다시 연다")
                try { callback.onScoStale() } catch (t: Throwable) { }
                for (st in streams) streamFail(s, st, "sco-stale", "stale")
            }
        }

        /* v326 🔎 문장이 끊긴 경로(cutWhy)와 마지막 침묵 측정값 — 아래 break 마다 기록 */
        var cutWhy = ""
        var lastDgQuietFor = -1L
        try {
            while (true) {
                if (s.cancelled || s.allFailed()) { cutWhy = "fail"; break }
                val n = try {
                    // v242: SCO 세션은 논블로킹 read — 소리가 안 들어와도 read 가 영원히 멈추지 않아 아래 벽시계 감시가 돌 수 있다
                    if (btInput) rec.read(shorts, 0, FRAME, AudioRecord.READ_NON_BLOCKING)
                    else rec.read(shorts, 0, FRAME)
                } catch (t: Throwable) {
                    -1
                }
                if (n <= 0) {
                    // v230: 한 스트림이 먼저 끝(endpointed)나도 듣기는 계속 — 모든 스트림이 끝났을 때만 나간다
                    if (s.stopRequested || s.cancelled || s.allFailed() || s.allDone()) { cutWhy = if (s.stopRequested) "stop" else if (s.allDone()) "server" else "fail"; break }
                    // v242: 프레임이 안 들어와도 벽시계로 SCO 무음 감시 (1.2초 MIC 재시도 · 3초 폰 마이크 전환)
                    scoWallClockTick()
                    /* v246 🎧 프레임이 0 이어도 0.5초마다 실제 입력 장치(routedDevice)를 확인해 보낸다 */
                    val noFrameWall = SystemClock.uptimeMillis()
                    if (noFrameWall - lastRouteWall >= ROUTED_DEVICE_MS) {
                        lastRouteWall = noFrameWall
                        emitInputDevice(callback, rec, "idle")
                    }
                    if (n == 0) { Thread.sleep(SCO_READ_IDLE_MS); continue }
                    readErrors++
                    // v242: SCO 는 3초 무음 감시가 기다릴 수 있게 read 오류를 넉넉히 (25 → 150)
                    if (readErrors > (if (btInput) 150 else 25)) {
                        Log.w(TAG, "마이크 읽기 실패가 계속돼서 중단")
                        for (st in streams) streamFail(s, st, "audio-capture", "read_failed")
                        break
                    }
                    Thread.sleep(20)
                    continue
                }
                readErrors = 0
                if (btInput) scoGotFrame = true
                val copy = ShortArray(n)
                System.arraycopy(shorts, 0, copy, 0, n)
                /* v326 🎛️ 게인 — 이어폰 모드·자동 대화(폰 마이크) 모두 튜닝값 earGain (v330 기본 1.8배) · SCO 입력은 BT_GAIN */
                if (s.earphone) applyBluetoothGain(copy, earGainCfg)
                else if (btTuned) applyBluetoothGain(copy, BT_GAIN)
                else applyBluetoothGain(copy, earGain)
                /* v278 🇰🇷 말 끝 억양용 최근 PCM — 마지막 ~1.4초만 남긴다 */
                try {
                    recentPcm.addLast(copy)
                    recentSamples += copy.size
                    while (recentSamples > recentMaxSamples && recentPcm.isNotEmpty()) {
                        recentSamples -= recentPcm.removeFirst().size
                    }
                } catch (t: Throwable) { }

                /* v243 🎧 이어폰 마이크(SCO) 자동 증폭(AGC) — 3.2배 증폭 뒤에도 -70~-50dB 로 너무 작아 Deepgram 이 받아 적지 못하던 문제
                   (준 제보 2026-12-19: "데시벨은 70에서 50 사이 왔다 갔다 하는데") — 소음 바닥을 따라가며
                   말소리 프레임(바닥보다 SCO_AGC_SPEECH_MARGIN_DB 이상 큼)은 -20dB 대로, 바닥 프레임은 -52dB 를 넘지 않게만 올린다 */
                var scoHeardNow = false
                if (btInput) {
                    /* v256 🔇 SCO 자동 증폭(AGC) 영구 끔 (v254 토글 제거) — 수동 증폭(earGainCfg, 최소 2.4배)과 문턱(earFloorCfg -26dB 게이트)이 직접 동작한다.
                       소음 바닥(scoNoiseDb) 추적과 scoHeardNow 계산은 그대로 두어 3초 무음 폴백·scoHeard 판정이 계속 동작한다 */
                    val dbIn = frameDb(copy)
                    if (!scoAgcInit) { scoNoiseDb = dbIn; scoAgcInit = true }
                    if (dbIn < scoNoiseDb) scoNoiseDb = dbIn else scoNoiseDb += (dbIn - scoNoiseDb) * SCO_AGC_NOISE_RISE
                    scoHeardNow = (dbIn > SCO_HEARD_DB && (dbIn - scoNoiseDb) >= SCO_AGC_SPEECH_MARGIN_DB)
                }

                // 핸드셰이크가 CONNECT_TIMEOUT_MS 를 넘기면 실패로 보고 구글 인식기로 넘어간다
                if (!s.anyOpen() && System.currentTimeMillis() - connectStarted > CONNECT_TIMEOUT_MS) {
                    for (st in streams) streamFail(s, st, "deepgram-ws", "connect_timeout")
                    break
                }

                val frameMs = n * 1000L / SAMPLE_RATE
                elapsedMs += frameMs
                val db = frameDb(copy)
                val bytes = pcm16Bytes(copy, n)

                /* v242: 소리가 들어왔는지 — SCO 가 실제로 소리를 보내는지 판정 (0-무음은 -90dB)
                   v243: -70~-50dB 소음 바닥에 속지 않게 '소음 바닥보다 SCO_AGC_SPEECH_MARGIN_DB 이상 큰 말소리'만 들렸다고 본다 */
                if (btInput && scoHeardNow) scoHeard = true
                /* v242 🎚️ 지금 마이크 소리(db) — 약 10번/초 화면(이어폰 설정 시트)에 보낸다 */
                val nowWall = SystemClock.uptimeMillis()
                if (nowWall - lastLevelWall >= LEVEL_EMIT_INTERVAL_MS) {
                    lastLevelWall = nowWall
                    try { callback.onLevelDb(db, if (micOnSco) "sco" else "phone") } catch (t: Throwable) { }
                }
                /* v246 🎧 실제 입력 장치 — 0.5초마다 한 번 (routedDevice 이름·종류) */
                if (nowWall - lastRouteWall >= ROUTED_DEVICE_MS) {
                    lastRouteWall = nowWall
                    emitInputDevice(callback, rec, "tick")
                }
                /* v242: 프레임이 들어오는 중에도 벽시계 SCO 무음 감시 (소리가 아주 작아 scoHeard 가 안 될 수 있다) */
                scoWallClockTick()

                /* v332 🔇 TTS 재생 중·직후 꼬리 구간 — 소리를 보내지 않고 0-무음만 흘려 자기 목소리를 받아 적지 않게 */
                if (ttsSuppressedNow()) {
                    val zeroSil = ByteArray(bytes.size)
                    for (st in streams) sendAudio(s, st, zeroSil)
                    continue
                }

                // ★ v204: 읽는 즉시 linear16 바이너리 프레임으로 전송한다 (20ms = 640바이트)
                // ★ v232: 🎧 소프트웨어 0-무음 게이트 비활성화 — 녹음된 실제 PCM 을 그대로 Deepgram 으로 보낸다
                //   (이어폰 마이크의 작은/부드러운 음성을 0 으로 잘라 보내 무반응·부분 인식이 나던 문제 수정.
                //    NOISE_GATE_ENABLED=false 이고, Deepgram Nova-3 자체 VAD 가 모든 음절을 판단한다)
                if (!softGateOn) {
                    // v232 🎧 이어폰 모드: 완화 — 녹음된 실제 PCM 을 그대로 Deepgram 으로 보낸다
                    for (st in streams) sendAudio(s, st, bytes)
                } else if (forceRaw) {
                    // v241: SCO 무음 폴백 뒤에는 게이트를 건너뛰고 실제 PCM 을 그대로 보낸다
                    for (st in streams) sendAudio(s, st, bytes)
                } else if (!warmedUp) {
                    // 워밍업(방 소음 측정) 프레임은 그대로 보낸다
                    for (st in streams) sendAudio(s, st, bytes)
                } else {
                    // v234 일반 자동 대화 모드·수동 마이크: v230 노이즈 게이트 그대로 —
                    //   소음 바닥보다 큰 말소리만 통과, 조용할 때는 0 PCM 을 흘려 Deepgram 이 배경 소음에 반응하지 않게
                    /* v235: 소음 바닥 + 마진 과 절대 최소 음량 중 큰 쪽을 넘어야 통과 — TV 등 먼 소리 차단 (v326: 아래 문턱으로 대체됨) */
                    /* v326 🎛️ 문턱 — 이어폰 모드는 earFloorCfg(SCO 고정 -26dB), 자동 대화(폰 마이크)는 튜닝 문턱 earFloorDb(기본 -42dB).
                       v235~v315 의 '소음 바닥 + 12dB 마진, 절대 최소 -38dB' 항은 없앴다 */
                    val gateFloorDb = if (s.earphone) earFloorCfg else earFloorDb
                    val loudNow = db > gateFloorDb
                    if (loudNow) gateHoldUntilMs = elapsedMs + GATE_HANGOVER_MS
                    val gateOpen = speechFound || loudNow || elapsedMs <= gateHoldUntilMs
                    if (gateOpen) {
                        while (preRoll.isNotEmpty()) {
                            val chunk = preRoll.removeFirst()
                            for (st in streams) sendAudio(s, st, chunk)
                        }
                        for (st in streams) sendAudio(s, st, bytes)
                    } else {
                        while (preRoll.size >= PREROLL_FRAMES) preRoll.removeFirst()
                        preRoll.addLast(bytes)
                        val silence = ByteArray(bytes.size)
                        for (st in streams) sendAudio(s, st, silence)
                    }
                }

                if (!warmedUp) {
                    /* v239 🔄 자동 — 워밍업 프레임의 원본 db 를 모아 평균을 낸다 (소음 문턱용 noiseDb 는 종전처럼 최솟값 · -50 자름) */
                    warmupSum += db
                    warmupN++
                    if (!noiseSeeded) {
                        noiseDb = db
                        noiseSeeded = true
                    } else if (db < noiseDb) {
                        noiseDb = db
                    }
                    if (elapsedMs >= WARMUP_MS) {
                        warmedUp = true
                        val ambientDb = if (warmupN > 0) warmupSum / warmupN else db
                        try { callback.onAmbient(ambientDb) } catch (t: Throwable) { }
                        if (noiseDb > NOISE_FLOOR_MAX_DB) noiseDb = NOISE_FLOOR_MAX_DB
                    }
                    if (s.cancelled || s.stopRequested || s.allFailed()) { cutWhy = if (s.stopRequested) "stop" else "fail"; break }
                    if (elapsedMs >= NO_SPEECH_MAX_MS) { cutWhy = "nospeech"; break }
                    continue
                }

                val voicedFrame = db > noiseDb + marginDb && db > voicedDb
                if (voicedFrame) {
                    voicedMs += frameMs
                    if (speechFound) {
                        if (db > peakDb) peakDb = db
                    } else {
                        if (voicedRun == 0) {
                            candPeakDb = db
                        } else if (db > candPeakDb) {
                            candPeakDb = db
                        }
                        voicedRun++
                        if (voicedRun >= VOICED_RUN_FRAMES) {
                            speechFound = true
                            peakDb = candPeakDb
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
                    } else if (db < noiseDb + NOISE_MARGIN_DB && db < voicedDb && noiseDb < speechNoiseCapDb) {
                        noiseDb = noiseDb * 0.95 + db * 0.05
                        if (noiseDb > speechNoiseCapDb) noiseDb = speechNoiseCapDb
                    }
                }

                if (s.cancelled || s.stopRequested) { cutWhy = if (s.stopRequested) "stop" else "cancel"; break }
                /* v318 🎧 6초 무음 자동 대기 (v379) — 발화(db > voicedDb)나 인식 결과가 없이 6초가 지나면 세션을 멈추고 onSilencePause 로 알린다 */
                val nowAct = SystemClock.uptimeMillis()
                if (db > voicedDb) lastActivityWall = nowAct
                if (s.lastResultAtMs > lastResultSeen) { lastResultSeen = s.lastResultAtMs; lastActivityWall = nowAct }
                if (nowAct - lastActivityWall >= SILENCE_PAUSE_MS) {
                    s.silencePaused = true
                    cutWhy = "idle10s"
                    break
                }
                // v230: 서버가 말 끝(speech_final)을 알려 왔거나 Finalize 결과가 오면 — 모든 스트림이 끝났을 때만 나간다
                //   (이어폰 듀얼 스트림에서 한쪽이 먼저 endpointed 되거나 실패해도 다른 스트림은 계속 듣는다)
                if (s.allFailed() || s.allDone()) { cutWhy = if (s.allDone()) "server" else "fail"; break }
                if (!speechFound && elapsedMs >= NO_SPEECH_MAX_MS) { cutWhy = "nospeech"; break }
                // v233: 이어폰 모드는 서버 endpointing 과 같은 1.6초 기준으로 로컬 침묵을 판정한다 (950ms 에서 먼저 끊기지 않게)
                /* v234: 이어폰 = endpointing(1.6초) · 일반 자동 대화·수동 = 넉넉한 최소 1.5초 기준 — 서로 섞이지 않게 */
                if (speechFound && elapsedMs - lastVoicedMs >= silenceBreakMs) {
                    /* v254 🐛 🔒 켜놓기 말하는 도중 끊김 — 목소리가 잠깐 작아져 voicedFrame(db > -40)이 안 서도
                       Deepgram 이 아직 받아 적고 있으면(최근 interim·final 결과가 silenceBreakMs 안) 문장이 끝난 게 아니다 → 끊지 않는다.
                       진짜로 말이 멈추면 Deepgram endpointing(speech_final) 또는 결과가 silenceBreakMs 동안 없을 때 세션이 끝난다 */
                    val dgLast = s.lastResultAtMs
                    val dgQuietFor = if (dgLast > 0L) SystemClock.uptimeMillis() - dgLast else Long.MAX_VALUE
                    lastDgQuietFor = dgQuietFor
                    if (dgQuietFor >= silenceBreakMs) { cutWhy = "local"; break }
                }
                if (elapsedMs >= s.maxMs) { cutWhy = "max"; break }
            }
        } finally {
            releaseAudioEffects(s)
            closeRecorder(rec)
            if (record === rec) record = null
        }

        /* v318 🎧 6초 무음 자동 대기 (v379)로 멈춘 세션 — 일반 no-speech 와 구분해 onSilencePause 로 알린다 */
        if (s.silencePaused && !s.cancelled && !s.stopRequested) {
            closeWebSocket(s, abort = true)
            releaseWarm()   /* v337 ⚡ 대기 진입 — warm 선연결도 즉시 닫는다 (과금 방어) */
            Log.i(TAG, "v318 6초 무음 자동 대기 — 세션 멈춤")
            callback.onSilencePause()
            callback.onEnd()
            return
        }
        if (s.allFailed()) {
            // 네트워크·WebSocket·인증 오류 → 조용히 구글 인식기로 폴백 (onError → listenWithRecognizer)
            closeWebSocket(s, abort = !s.anyOpen())
            if (!s.cancelled) {
                Log.w(TAG, "스트리밍 실패(${s.firstFailCode()}: ${s.firstFailMessage()})")
                callback.onError(s.firstFailCode(), s.firstFailMessage())
                callback.onEnd()
            } else {
                callback.onEnd()
            }
            return
        }
        if (s.cancelled) {
            closeWebSocket(s, abort = true)
            callback.onEnd()
            return
        }

        // v232 🎧 이미 Deepgram 스트림 중 하나라도 유효한 텍스트(final/interim)를 돌려줬으면
        //   로컬 speechOk 가 false 여도 버리지 않고 그 결과를 살린다 (작은 이어폰 음성으로 무반응·부분 인식이 나던 문제)
        var dgHeard = false
        synchronized(s.lock) {
            for (st in s.streams) {
                val hasFinal = st.finalSegments.any { cleanupTranscript(st.dgLang, it).isNotBlank() }
                val hasInterim = cleanupTranscript(st.dgLang, st.interimRaw).isNotBlank()
                if (hasFinal || hasInterim) { dgHeard = true; break }
            }
        }
        val strictSpeechOk = speechFound && voicedMs >= MIN_VOICED_MS && peakDb >= noiseDb + peakMarginDb
        /* v234: dgHeard 완화(작은 이어폰 음성 살리기)는 이어폰 모드에만 — 일반 모드는 v231 이전의 판정 그대로 */
        val speechOk = strictSpeechOk || (s.earphone && dgHeard)
        if (!speechOk) {
            Log.i(TAG, "말이 없음 (voiced=${voicedMs}ms, ${elapsedMs}ms, noise=$noiseDb, peak=$peakDb)")
            /* v337 ⚡ 대화 활성 중이면 소켓을 닫지 않고 warm 풀로 — TTS 동안 KeepAlive 만 보내고 다음 턴에 재사용 */
            val parkedNoSpeech = parkWarm(s, warmSig, streams)
            if (!parkedNoSpeech) closeWebSocket(s, abort = !s.anyOpen())
            callback.onNoSpeech()
            callback.onEnd()
            return
        }

        // v226: 아직 끝나지 않은 스트림(둘 중 하나가 먼저 speech_final 을 줬어도)에 Finalize 를 보내
        //   두 후보를 모두 받은 뒤 스크립트·confidence 로 하나만 고른다
        for (st in streams) {
            if (!st.endpointed && !st.finalized && !st.failed && !st.socketClosed) {
                requestFinalize(s, st)
            }
        }
        val deadline = System.currentTimeMillis() + FINALIZE_WAIT_MS
        while (System.currentTimeMillis() < deadline) {
            val done = synchronized(s.lock) { s.allDone() || s.cancelled }
            if (done) break
            try {
                Thread.sleep(15)
            } catch (e: InterruptedException) {
                break
            }
        }
        val picked: Pair<Stream, String>? = synchronized(s.lock) {
            for (st in s.streams) st.delivered = true
            bestCandidate(s)
        }
        val text = picked?.second ?: ""
        val failedNow = s.allFailed() && text.isBlank()
        /* v337 ⚡ 턴이 끝나도 대화 활성이면 WebSocket 유지 — TTS 읽는 동안 마이크 전송 0 · KeepAlive 만 (대기·모드 종료면 즉시 닫힘) */
        val parkedFinal = if (failedNow) false else parkWarm(s, warmSig, streams)
        if (!parkedFinal) closeWebSocket(s, abort = !s.anyOpen() || failedNow)
        if (s.cancelled) {
            callback.onEnd()
            return
        }
        if (failedNow) {
            Log.w(TAG, "스트리밍 실패(${s.firstFailCode()}: ${s.firstFailMessage()})")
            callback.onError(s.firstFailCode(), s.firstFailMessage())
            callback.onEnd()
            return
        }
        Log.i(TAG, "인식 끝(스트리밍): \"$text\" (${picked?.first?.dgLang ?: "-"})")
        /* v326 🔎 끊긴 경로와 근거를 남긴다 — MainActivity 가 srFinal{why, info} 로 화면 cut= 진단에 보여 준다 */
        val cutInfo = "silenceBreakMs=${silenceBreakMs} dgQuietFor=$lastDgQuietFor endpointed=${try { s.streams.count { it.endpointed } } catch (t: Throwable) { -1 }} finalized=${try { s.streams.count { it.finalized } } catch (t: Throwable) { -1 }} elapsed=${elapsedMs}ms voicedGap=${elapsedMs - lastVoicedMs}ms"
        lastCutWhy = if (cutWhy.isBlank()) "server" else cutWhy
        lastCutInfo = cutInfo
        Log.i(TAG, "v326 cut why=$lastCutWhy $cutInfo len=${text.length}")
        /* v251 ⚠️ 고른 스트림의 최종 결과에서 확신도가 낮은 단어만 — 있으면 onResult 직전에 onConfidence 로 넘긴다 */
        val lowWords: List<String> = if (picked != null) {
            synchronized(s.lock) { lowConfWords(picked.first.finalWords) }
        } else emptyList()
        if (lowWords.isNotEmpty()) {
            try { callback.onConfidence(lowWords) } catch (t: Throwable) { }
        }
        /* v278 🇰🇷 말 끝 억양(피치) — 최근 PCM 의 발화 끝 0.35초 vs 앞 0.35초 → rising/falling/flat */
        lastPitchDir = try { PitchTail.directionFrames(recentPcm, SAMPLE_RATE) } catch (t: Throwable) { "flat" }
        if (text.isBlank()) {
            callback.onNoSpeech()
        } else {
            callback.onResult(text)
        }
        callback.onEnd()
    }

    /** v226: 잠금 안에서 — 스트림들의 지금 미리보기 중 가장 나은 후보를 고른다 */
    private fun bestCandidate(s: Session): Pair<Stream, String>? {
        var best: Stream? = null
        var bestText = ""
        for (st in s.streams) {
            val raw = if (st.finalSegments.isNotEmpty()) st.finalSegments.joinToString(" ")
                      else st.interimRaw
            val tx = cleanupTranscript(st.dgLang, raw)
            if (tx.isBlank()) continue
            val cur = best
            if (cur == null) {
                best = st
                bestText = tx
                continue
            }
            val pick = pickBetter(cur.dgLang, bestText, cur.confidence, st.dgLang, tx, st.confidence)
            if (pick == 1) {
                best = st
                bestText = tx
            }
        }
        val b = best ?: return null
        return Pair(b, bestText)
    }

    /**
     * v204: 서버에서 오는 Results 메시지를 처리한다 (OkHttp 리더 스레드).
     *   · !is_final (중간 결과) → 지금까지 최종 조각 + 이번 중간 조각을 cleanup 해서 onPartial
     *   · is_final → finalSegments 에 쌓는다 (최종 발화는 오디오 스레드가 onResult 로 넘긴다)
     *   · speech_final → 말 끝 확정(endpointed) · from_finalize → Finalize 응답 도착(finalized)
     *   · v226: 두 스트림이면 각 스트림의 미리보기 중 스크립트·confidence 로 고른 하나만 onPartial 로 보낸다
     */
    private fun handleResults(s: Session, st: Stream, obj: JSONObject) {
        val alt = obj.optJSONObject("channel")
            ?.optJSONArray("alternatives")
            ?.optJSONObject(0)
        val raw = alt?.optString("transcript", "") ?: ""
        val conf = alt?.optDouble("confidence", 0.0) ?: 0.0
        /* v251 ⚠️ 낱말별 확신도 — channel.alternatives[0].words[] = {word, confidence, …} */
        val wordsArr = alt?.optJSONArray("words")
        val isFinal = obj.optBoolean("is_final", false)
        val speechFinal = obj.optBoolean("speech_final", false)
        val fromFinalize = obj.optBoolean("from_finalize", false)
        var preview: String? = null
        synchronized(s.lock) {
            if (st.delivered || s.cancelled || st.failed) return
            /* v254 🐛 말하는 도중 끊김 방지 — 글자가 조금이라도 들어오면 Deepgram 이 아직 듣고 있다는 신호 */
            if (raw.isNotBlank()) s.lastResultAtMs = SystemClock.uptimeMillis()
            if (isFinal) {
                if (raw.isNotBlank()) {
                    st.finalSegments.add(raw)
                    if (conf > st.confidence) st.confidence = conf
                    /* v251 ⚠️ 이 최종 조각의 낱말별 확신도도 모아 둔다 (words[] 가 없으면 그냥 건너뜀) */
                    if (wordsArr != null) {
                        for (wi in 0 until wordsArr.length()) {
                            val w = wordsArr.optJSONObject(wi) ?: continue
                            val wd = w.optString("word", "").trim().ifEmpty { w.optString("punctuated_word", "").trim() }
                            if (wd.isEmpty()) continue
                            val wc = w.optDouble("confidence", 1.0)
                            st.finalWords.add(Pair(wd, if (wc.isNaN()) 1.0 else wc))
                        }
                    }
                }
                st.interimRaw = ""
                if (speechFinal) st.endpointed = true
                if (fromFinalize) st.finalized = true
            } else if (raw.isNotBlank()) {
                st.interimRaw = raw
                if (conf > st.confidence) st.confidence = conf
            }
            val parts = if (st.finalSegments.isEmpty()) st.interimRaw
                        else if (st.interimRaw.isBlank()) st.finalSegments.joinToString(" ")
                        else st.finalSegments.joinToString(" ") + " " + st.interimRaw
            if (parts.isNotBlank()) {
                st.preview = cleanupTranscript(st.dgLang, parts)
                val best = bestCandidate(s)
                val bestText = best?.second ?: ""
                if (bestText.isNotBlank() && bestText != s.lastPartial) {
                    s.lastPartial = bestText
                    preview = bestText
                }
            }
        }
        val p = preview
        if (!p.isNullOrBlank()) {
            try {
                s.callback.onPartial(p)
            } catch (t: Throwable) {
                Log.w(TAG, "onPartial 오류: ${t.message}")
            }
        }
    }

    /**
     * v204: 딥그램 실시간 WebSocket 수신기 — 스트림(언어)마다 하나씩 붙는다.
     *   onOpen 에서 그동안 모아 둔 오디오(pending)를 순서대로 흘려보내고,
     *   연결이 끊기거나 실패하면 그 스트림을 failed 로 표시한다 (모든 스트림이 실패하면 오디오 스레드가 onError → 구글 폴백).
     */
    private inner class StreamListener(
        private val s0: Session,
        val st: Stream
    ) : WebSocketListener() {
        /* v337 ⚡ 선연결 재사용 — owner 가 있으면 그 세션(다음 턴)으로 메시지를 넘긴다 */
        private val s: Session get() = st.owner ?: s0

        override fun onOpen(webSocket: WebSocket, response: Response) {
            synchronized(s.lock) {
                if (s.cancelled || st.failed) {
                    try {
                        webSocket.cancel()
                    } catch (t: Throwable) {
                        // 무시
                    }
                    return
                }
                st.ws = webSocket
                st.socketOpen = true
                for (chunk in st.pending) {
                    if (!webSocket.send(chunk.toByteString())) {
                        streamFail(s, st, "deepgram-ws", "send_failed")
                        break
                    }
                }
                st.pending.clear()
                st.pendingBytes = 0
            }
            Log.i(TAG, "WebSocket 연결됨 (${st.dgLang} · ${response.code})")
        }

        override fun onMessage(webSocket: WebSocket, text: String) {
            if (s.cancelled) return
            val trimmed = text.trim()
            if (!trimmed.startsWith("{")) return          // "KeepAlive" 같은 평문은 무시
            val obj = try {
                JSONObject(trimmed)
            } catch (t: Throwable) {
                return
            }
            when (obj.optString("type")) {
                "Results" -> handleResults(s, st, obj)
                "SpeechStarted" -> { try { s.callback.onSpeechStart() } catch (t: Throwable) { } }   // v336 vad_events — 서버가 말 시작을 알려 준다
                "UtteranceEnd" -> {}                       // vad_events — 최종 결과는 speech_final/CloseStream 으로 온다
                "Error" -> {
                    val msg = obj.optString("message", obj.optString("err_msg", "error"))
                    Log.w(TAG, "deepgram stream error(${st.dgLang}): $msg")
                    streamFail(s, st, "deepgram-ws", msg)
                    try {
                        webSocket.cancel()
                    } catch (t: Throwable) {
                        // 무시
                    }
                }
                else -> {}                                 // Metadata · KeepAlive 등
            }
        }

        override fun onMessage(webSocket: WebSocket, bytes: ByteString) {
            // Deepgram 은 JSON 텍스트만 보낸다
        }

        override fun onClosing(webSocket: WebSocket, code: Int, reason: String) {
            try {
                webSocket.close(1000, null)
            } catch (t: Throwable) {
                // 무시
            }
        }

        override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
            synchronized(s.lock) {
                st.socketClosed = true
                // 우리가 닫으라고 한 게 아닌데 결과도 없이 끊겼으면 실패로 본다
                if (!s.closeRequested && !s.cancelled && !st.delivered &&
                    !st.endpointed && !st.finalized && !st.failed
                ) {
                    st.failed = true
                    st.failCode = "deepgram-ws"
                    st.failMessage = "closed_$code"
                }
            }
        }

        override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
            if (s.cancelled) return
            val httpCode = response?.code ?: 0
            synchronized(s.lock) {
                st.socketClosed = true
                if (st.failed || st.delivered || s.closeRequested || st.endpointed || st.finalized) return
                st.failed = true
                st.failCode = if (httpCode == 401 || httpCode == 403) "deepgram-auth" else "deepgram-ws"
                st.failMessage = if (httpCode != 0) "http_$httpCode" else (t.message ?: "ws_failure")
            }
            Log.w(TAG, "WebSocket 실패(${st.dgLang}): ${st.failMessage}")
        }
    }

    /** v226: 스트림 하나를 실패로 표시한다 */
    private fun streamFail(s: Session, st: Stream, code: String, message: String) {
        synchronized(s.lock) {
            if (st.failed) return
            st.failed = true
            st.failCode = code
            st.failMessage = message
        }
    }

    /**
     * v204: 읽은 PCM(linear16)을 이 스트림의 WebSocket 바이너리 프레임으로 보낸다.
     *   아직 핸드셰이크(onOpen) 전이면 pending 에 순서대로 모아 둔다 (최대 5초).
     *   onOpen 플러시와 순서가 꼬이지 않도록 전송·적재 모두 lock 안에서 한다.
     */
    private fun sendAudio(s: Session, st: Stream, bytes: ByteArray) {
        synchronized(s.lock) {
            if (s.cancelled || st.failed || st.socketClosed) return
            val ws = st.ws
            if (st.socketOpen && ws != null && st.pending.isEmpty()) {
                if (!ws.send(bytes.toByteString())) streamFail(s, st, "deepgram-ws", "send_failed")
            } else if (st.pendingBytes + bytes.size <= MAX_PENDING_BYTES) {
                st.pending.add(bytes)
                st.pendingBytes += bytes.size
            }
        }
    }

    /** v204: 말이 끝났으니 지금까지 보낸 오디오의 최종 결과를 내 달라고 요청한다 */
    private fun requestFinalize(s: Session, st: Stream) {
        synchronized(s.lock) {
            val ws = st.ws
            if (st.socketOpen && ws != null) {
                val ok = ws.send("{\"type\":\"Finalize\"}")
                Log.i(TAG, "Finalize 전송(${st.dgLang}) ok=$ok")
            }
        }
    }

    /** v204: 모든 스트림에 CloseStream 을 보내고 연결을 닫는다 (abort=true 면 남은 것을 버리고 바로 끊는다) */
    private fun closeWebSocket(s: Session, abort: Boolean) {
        synchronized(s.lock) {
            s.closeRequested = true
            for (st in s.streams) {
                val ws = st.ws ?: continue
                try {
                    if (abort) {
                        ws.cancel()
                    } else {
                        if (st.socketOpen) ws.send("{\"type\":\"CloseStream\"}")
                        ws.close(1000, "done")
                    }
                } catch (t: Throwable) {
                    // 무시
                }
            }
        }
    }

    /** v241: 마지막 openRecord 실패 이유 (audio_record / record_not_initialized) */
    @Volatile private var lastRecordError: String = ""

    /**
     * v241→v242: AudioRecord 생성 — btInput 이면 SCO 입력(VOICE_COMMUNICATION + 선호 장치), 아니면 폰 본체 마이크.
     *  실패하면 null + lastRecordError. (이어폰 마이크가 무음일 때 폰 마이크로 갈아끼우는 데에도 쓴다)
     *  source > 0 이면 그 소스로 만든다 (v242: SCO MIC 소스 재시도 = MediaRecorder.AudioSource.MIC)
     */
    private fun openRecord(btInput: Boolean, s: Session, source: Int = 0): AudioRecord? {
        lastRecordError = ""
        val minBuf = AudioRecord.getMinBufferSize(
            SAMPLE_RATE,
            AudioFormat.CHANNEL_IN_MONO,
            AudioFormat.ENCODING_PCM_16BIT
        )
        val bufSize = max(if (minBuf > 0) minBuf * 2 else 0, FRAME * 8)
        val rec = try {
            @Suppress("MissingPermission")
            AudioRecord(
                // v221: 이어폰 모드·고소음 억제 — 통화용 마이크 소스(VOICE_COMMUNICATION)로 주변 소음·에코를 줄인다
                // v230: 블루투스 이어폰 마이크(SCO·BLE)로 듣는 중이면 VOICE_COMMUNICATION 을 강제한다
                // v242: source > 0 이면 그 소스로 (SCO 소리 없음 → MIC 소스 재시도)
                when {
                    source > 0 -> source
                    noScoMode && !btInput && !s.earphone -> MediaRecorder.AudioSource.MIC
                    btInput || s.earphone || s.noiseGate -> MediaRecorder.AudioSource.VOICE_COMMUNICATION
                    else -> MediaRecorder.AudioSource.VOICE_RECOGNITION
                },
                SAMPLE_RATE,
                AudioFormat.CHANNEL_IN_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
                bufSize
            )
        } catch (t: Throwable) {
            lastRecordError = t.message ?: "audio_record"
            Log.w(TAG, "AudioRecord 생성 실패: ${t.message}")
            return null
        }
        if (rec.state != AudioRecord.STATE_INITIALIZED) {
            try { rec.release() } catch (t: Throwable) { }
            lastRecordError = "record_not_initialized"
            return null
        }
        if (noScoMode && !btInput && !s.earphone) preferBuiltinMic(rec)
        return rec
    }

    /** v328 🎤 자동 모드(noSco1) — 입력을 폰 본체 마이크(TYPE_BUILTIN_MIC)로 고정한다 (시스템이 BT 이어폰을 SCO 로 돌리지 않게) */
    private fun preferBuiltinMic(rec: AudioRecord) {
        try {
            val am = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
            val dev = am.getDevices(AudioManager.GET_DEVICES_INPUTS).firstOrNull {
                it.type == AudioDeviceInfo.TYPE_BUILTIN_MIC
            } ?: return
            rec.setPreferredDevice(dev)
        } catch (t: Throwable) { }
    }

    /** v246 🎧 실제 입력 장치 읽기 — AudioRecord.getRoutedDevice() (API 24+) 의 productName · type. 없으면 null */
    private fun routedDeviceOf(rec: AudioRecord?): Pair<String, Int>? {
        try {
            if (rec == null) return null
            val d: AudioDeviceInfo = rec.routedDevice ?: return null
            val nm = try { d.productName?.toString() ?: "" } catch (t: Throwable) { "" }
            return Pair(if (nm.isBlank()) ("type:" + d.type) else nm, d.type)
        } catch (t: Throwable) {
            return null
        }
    }

    /** v246 🎧 실제 입력 장치를 로그 + 화면에 알린다 — routedDevice=OPPO Enco Air2i type=7 (TYPE_BLUETOOTH_SCO) · 없으면 name="" type=-1 */
    private fun emitInputDevice(callback: Callback, rec: AudioRecord?, tag: String) {
        val p = routedDeviceOf(rec)
        val name = p?.first ?: ""
        val type = p?.second ?: -1
        try { Log.i(TAG, "v246 routedDevice=$tag name=$name type=$type") } catch (t: Throwable) { }
        try { callback.onInputDevice(name, type) } catch (t: Throwable) { }
    }

    /** v135 규칙: 이어폰 입력 장치를 AudioRecord 에 직접 지정한다 */
    private fun preferBluetoothInput(rec: AudioRecord) {
        try {
            val am = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
            /* v241: SCO 를 먼저 고른다 — BLE_HEADSET(LE Audio) 이 함께 보여도 실제 입력은 SCO 인 이어폰이 많다 */
            val ins = am.getDevices(AudioManager.GET_DEVICES_INPUTS)
            val input = ins.firstOrNull { d -> d.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO }
                ?: ins.firstOrNull { d ->
                    Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && d.type == AudioDeviceInfo.TYPE_BLE_HEADSET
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
    private fun waitForBluetoothLink(s: Session) {
        val am = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
        val deadline = System.currentTimeMillis() + BT_LINK_WAIT_MS
        while (System.currentTimeMillis() < deadline) {
            if (s.cancelled || s.stopRequested) return
            val ready = try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    /* v241: 통신 장치가 '무언가'가 아니라 이어폰(SCO·BLE)인지 확인한다 */
                    val cur = am.communicationDevice
                    cur != null && (cur.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                        cur.type == AudioDeviceInfo.TYPE_BLE_HEADSET)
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

    /** v146 규칙: 블루투스 마이크의 작은 소리를 gain 배로 (Short 범위로 클리핑) — 일반 2.0 · 이어폰 2.8 */
    private fun applyBluetoothGain(frame: ShortArray, gain: Float = BT_GAIN) {
        val lo = Short.MIN_VALUE.toInt()
        val hi = Short.MAX_VALUE.toInt()
        for (i in frame.indices) {
            val v = (frame[i] * gain).toInt()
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

    /**
     * v221: AudioRecord 오디오 세션에 NoiseSuppressor · AcousticEchoCanceler 를 건다.
     *  기기가 지원하지 않거나 예외가 나면 조용히 넘어간다 (녹음은 그대로 진행).
     */
    private fun enableAudioEffects(rec: AudioRecord, s: Session) {
        val sid = try { rec.audioSessionId } catch (t: Throwable) { 0 }
        if (sid <= 0) return
        try {
            if (NoiseSuppressor.isAvailable()) {
                val ns = NoiseSuppressor.create(sid)
                if (ns != null) {
                    ns.enabled = true
                    s.ns = ns
                    Log.i(TAG, "NoiseSuppressor 켬 (session=$sid)")
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "NoiseSuppressor 무시: ${t.message}")
        }
        try {
            if (AcousticEchoCanceler.isAvailable()) {
                val aec = AcousticEchoCanceler.create(sid)
                if (aec != null) {
                    aec.enabled = true
                    s.aec = aec
                    Log.i(TAG, "AcousticEchoCanceler 켬 (session=$sid)")
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "AcousticEchoCanceler 무시: ${t.message}")
        }
    }

    private fun releaseAudioEffects(s: Session) {
        try { s.ns?.release() } catch (t: Throwable) { }
        try { s.aec?.release() } catch (t: Throwable) { }
        s.ns = null
        s.aec = null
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
