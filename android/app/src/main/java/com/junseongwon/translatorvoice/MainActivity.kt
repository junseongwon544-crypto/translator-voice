package com.junseongwon.translatorvoice

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.app.AlarmManager
import android.app.AlertDialog
import android.app.Dialog
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.content.ActivityNotFoundException
import android.content.ComponentName
import android.content.ClipboardManager
import android.content.ClipData
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.pm.ShortcutInfo
import android.content.pm.ShortcutManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.drawable.Icon
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.pdf.PdfRenderer
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.Uri
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.media.AudioDeviceInfo
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.ExifInterface
import android.media.MediaMetadataRetriever
import android.media.MediaPlayer
import android.media.MediaRecorder
import android.media.projection.MediaProjectionManager
import android.media.projection.MediaProjectionConfig
import android.media.audiofx.LoudnessEnhancer
import android.location.Address
import android.location.Geocoder
import android.media.MediaScannerConnection
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import android.os.PowerManager
import android.os.SystemClock
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.provider.MediaStore
import android.provider.Settings
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.telephony.TelephonyManager
import android.text.TextUtils
import android.util.Base64
import android.util.Log
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowInsets
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import android.webkit.ConsoleMessage
import android.webkit.CookieManager
import android.webkit.DownloadListener
import android.webkit.GeolocationPermissions
import android.webkit.JavascriptInterface
import android.webkit.PermissionRequest
import android.webkit.RenderProcessGoneDetail
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.window.OnBackInvokedCallback
import android.window.OnBackInvokedDispatcher
import android.widget.FrameLayout
import androidx.activity.ComponentDialog
import androidx.activity.OnBackPressedCallback
import androidx.webkit.WebSettingsCompat
import androidx.webkit.WebViewAssetLoader
import androidx.webkit.WebViewFeature
import androidx.core.content.FileProvider
import androidx.core.app.NotificationManagerCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import com.google.mlkit.common.model.DownloadConditions
import com.google.mlkit.common.model.RemoteModelManager
import com.google.mlkit.nl.translate.TranslateLanguage
import com.google.mlkit.nl.translate.TranslateRemoteModel
import com.google.mlkit.nl.translate.Translation
import com.google.mlkit.nl.translate.Translator
import com.google.mlkit.nl.translate.TranslatorOptions
import com.google.android.gms.tasks.Tasks
import com.google.mlkit.vision.barcode.BarcodeScannerOptions
import com.google.mlkit.vision.barcode.BarcodeScanning
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.TextRecognizer
import com.google.mlkit.vision.text.chinese.ChineseTextRecognizerOptions
import com.google.mlkit.vision.text.japanese.JapaneseTextRecognizerOptions
import com.google.mlkit.vision.text.korean.KoreanTextRecognizerOptions
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.FileOutputStream
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicInteger

/**
 * 통역 카드 — 웹 페이지(sites/translator-voice/index.html)를 그대로 띄우고,
 * 웹에서 안 되는 세 가지를 기기 안에서 해 준다.
 *
 *  1) 번역      : Google ML Kit 기기 안 번역 (언어팩을 한 번 받으면 인터넷 없이 동작)
 *  2) 음성인식  : whisper.cpp (Whisper base) — 모델을 앱에 품고 있어서 인터넷 없이 100% 기기 안
 *  3) 읽어 주기 : Android TextToSpeech (블루투스 이어폰으로도 출력)
 *
 * 웹 페이지는 window.AndroidBridge 가 있을 때만 이 기능을 쓰고,
 * 없으면(그냥 크롬/사파리) 기존 인터넷 번역·Web Speech 그대로 동작한다.
 */
class MainActivity : Activity() {

    private lateinit var webView: WebView
    // v194: WebView 를 담는 바탕 틀 — 상태바·내비게이션 바·키보드 자리만큼 '틀'에 여백을 주어
    //   WebView 자체를 안전한 영역 안으로 줄인다 (고정 창이 상태바·3버튼 바에 겹치지 않게)
    private lateinit var rootFrame: FrameLayout
    private lateinit var assetLoader: WebViewAssetLoader
    private val ui = Handler(Looper.getMainLooper())

    // ---- v147: API 키·AI 설정을 앱 기기에도 남긴다 ----
    // 준 신고(2026-12-16): "업데이트할 때마다 key를 재설정해 줘야 하는 것 같은데 자동으로 설정 안 돼?"
    //   앱을 업데이트(재설치)하면 WebView 의 localStorage 가 비워져 Gemini·Cloudflare 키가 사라졌다.
    //   그래서 키·AI 설정은 SharedPreferences("jb_ai_prefs")에도 같이 적어 두고,
    //   페이지가 부팅할 때 localStorage 가 비어 있으면 기기에서 그대로 되살린다
    //   (JsBridge.savePref · loadAllPrefs · removePref).
    private val aiPrefs by lazy { getSharedPreferences("jb_ai_prefs", Context.MODE_PRIVATE) }

    // ---- v188: 카메라로 사진을 찍는 사이 화면이 다시 만들어져도 찍은 사진을 잃지 않게 ----
    //  준 제보(2026-12-17): "🍽️ 메뉴판 · 🧾 영수증 사진찍기만 확인 누르면 앱이 꺼져요"
    //   · MIUI(샤오미)는 카메라 앱이 앞에 있는 동안 June bee 의 화면을 메모리에서 죽이고,
    //     사진을 확인해 돌아오면 MainActivity 를 새로 만들어 onActivityResult 를 준다.
    //   · 새로 만들어진 화면은 onSaveInstanceState 를 받지 못한다(프로세스가 통째로 죽었으므로).
    //     그래서 카메라 앱을 열기 **전에** SharedPreferences 에 찍을 파일의 URI·경로를 적어 두고,
    //     onCreate 에서 되살린다 → onActivityResult 가 사진을 제대로 찾아 축소·전달한다.
    private val camPrefs by lazy { getSharedPreferences("jb_camera_shot", Context.MODE_PRIVATE) }

    // ---- v128: 앱 다리(AndroidBridge) 자동 복구 ----
    // 카톡 같은 다른 앱에 갔다 오면 WebView 렌더러가 백그라운드에서 죽는 경우가 있다.
    // 그러면 화면은 그대로 남아 있는데 window.AndroidBridge 만 사라져서 무료(웹) 버전 화면이 된다.
    // 화면으로 돌아올 때마다 다리가 살아 있는지 확인하고, 끊겼으면 다시 붙인다.
    private var pageLoaded = false          // onPageFinished 에서 true
    @Volatile private var pageResumed = false   // v189: 앱이 지금 화면 앞에 있는지 (렌더러 죽음 처리 판단)
    private var bridgeRepairs = 0           // 이 화면에서 다시 붙인 횟수 (무한 반복 방지)
    private var bridgeProbeToken = 0        // 늦게 도착한 확인 응답을 버리기 위한 번호

    // ---- v165: 🐝 홈 화면 위젯 '빠른 번역' ----
    //  준 요청(2026-12-16): "위젯 버튼 누르면 앱이 열리자마자 해당 언어 수동 모드 마이크가 바로 켜지게"
    //  · 위젯 → EXTRA_WIDGET_MIC("left"|"right") → 페이지 부팅 뒤 window.jbWidgetStartMic(side)
    //  · 앱이 이미 떠 있으면 onNewIntent 로 들어온다 (launchMode=singleTop)
    private var pendingWidgetMic = ""        // 아직 페이지에 넘기지 못한 위젯 요청 ("left"/"right")
    private var widgetMicSent = 0            // 늦게 도착한 예전 요청을 버리기 위한 번호

    // ---- v166: ✈️ 위젯 '공항 · 비행기' ----
    //  준 요청(2026-12-16): "그리고 위젯으로도"
    //  · 위젯 → EXTRA_WIDGET_ACTION("airport") → 페이지 부팅 뒤 window.jbWidgetOpenAirport()
    //  · 이 창은 #airportModal — 🛫 공항 혼잡도 · 내 비행기(지연·게이트 확인)
    private var pendingWidgetAirport = false // 아직 페이지에 넘기지 못한 공항 요청
    private var widgetAirportSent = 0        // 늦게 도착한 예전 요청을 버리기 위한 번호

    // ---- v223 🎓 유튜브 학습 — 유튜브·Clipdown 앱 '공유 → June bee' (ACTION_SEND text/plain) ----
    //  · EXTRA_TEXT 의 유튜브 링크를 적어 두고, 페이지가 준비되면 window.jb223OnSharedUrl(url)
    //  · 「이 영상을 학습할까요?」 확인 팝업 → 확인 시 🎓 유튜브 학습 모달 자동 로드·재생
    private var pendingSharedUrl = ""       // 아직 페이지에 넘기지 못한 공유 링크
    private var sharedUrlSent = 0           // 늦게 도착한 예전 요청을 버리기 위한 번호

    // ---- v280 🆘 SOS 홈 화면 바로가기 — junebee://sos?sos=1 또는 extra 로 열리면 SOS 창을 바로 연다 ----
    private var pendingSosShortcut = false  // 아직 페이지에 넘기지 못한 SOS 바로가기 요청
    private var sosShortcutSent = 0         // 늦게 도착한 예전 요청을 버리기 위한 번호
    // ---- v348 🐝 BeeChat 홈 화면 바로가기 · 딥링크 (junebee://beechat) ----
    private var pendingMessengerShortcut = false   // 아직 페이지에 넘기지 못한 BeeChat 바로가기/알림 열기 요청
    private var messengerShortcutQuery = ""        // "open=chat&from=…" 같은 쿼리 (알림 탭이면 open=call&callId=…)
    private var messengerShortcutSent = 0          // 늦게 도착한 예전 요청 버림
    // ---- v372 🧷 화면 유지/복원 — 콜드 스타트(새 실행)에서만 설정된 메인 화면으로 연다 ----
    private var v372FreshLaunch = true             // onCreate(savedInstanceState == null) 일 때만 true
    private var v372PageLoadSent = 0
    @Volatile private var v372FcmToken = ""
    // ---- v360 🔔 항공권 가격 알림 탭 — 알림을 누르면 앱이 열리며 window.jb360OpenFlights(origin, dest, departDate) ----
    private var pendingOpenFlights = false
    private var pendingFlightsOrigin = ""
    private var pendingFlightsDest = ""
    private var pendingFlightsDepart = ""
    private var openFlightsSent = 0
    // ---- v279 🛡️ 공유 → 주소 판독 — 다른 앱에서 주소를 공유하면 window.jb279OnSharedUrl(url) 로 판독 모달 ----
    private var pendingSharedInspect = ""   // 아직 페이지에 넘기지 못한 공유 주소
    private var sharedInspectSent = 0       // 늦게 도착한 예전 요청을 버리기 위한 번호

    // ---- v435 ✈️ 170번 공항 지오펜스 — Geofence EXIT → window.jbAirportTaxi.onAirportExit(JSON) ----
    private var pendingAirportExit = ""      // 아직 페이지에 넘기지 못한 공항 이탈 정보(JSON)
    private var airportExitSent = 0          // 늦게 도착한 예전 전달을 버리기 위한 번호
    private var airportExitTries = 0         // 페이지 준비 지연 재시도 횟수 (무한 반복 방지)

    // ---- v435 📧 172번 공유 예약 확인 메일 — v279 주소 판독보다 먼저 window.jbSharedMail.onReceive(text) ----
    @Volatile private var queuedSharedMail = ""   // JS 가 아직 못 가져간 공유 예약 메일 원문 (pollSharedMail 로도 꺼낸다 · 메모리에만 둔다)
    private var pendingSharedMail = ""       // 아직 페이지에 넘기지 못한 공유 예약 메일
    private var sharedMailSent = 0           // 늦게 도착한 예전 전달을 버리기 위한 번호
    private var sharedMailTries = 0          // 페이지 준비 지연 재시도 횟수
    private val airportPrefs by lazy { getSharedPreferences("jb_airport_geofence", MODE_PRIVATE) }

    // ---- v185: 📸 위젯 미니 팝업 '카메라 번역' ----
    //  · 미니 팝업 → EXTRA_WIDGET_ACTION("camera") → 페이지 부팅 뒤 window.jbWidgetAction('camera')
    private var pendingWidgetCamera = false  // 아직 페이지에 넘기지 못한 카메라 번역 요청
    private var widgetCameraSent = 0         // 늦게 도착한 예전 요청을 버리기 위한 번호

    // ---- v205: 위젯 하단 3버튼 — 🍽️ 메뉴주문("menu") · 🚕 택시("taxi") · 🪪 출국심사("exam") ----
    //  · 위젯 → EXTRA_WIDGET_ACTION(action) → 페이지 부팅 뒤 window.jbWidgetAction(action)
    //  · exam 은 페이지에서 기존 지문·비밀번호 잠금을 먼저 통과한 뒤 출국심사 한꺼번에 보기 창을 연다
    private var pendingWidgetPageAction = ""   // 아직 페이지에 넘기지 못한 위젯 버튼 요청 (menu/sos/exam)
    private var widgetPageActionSent = 0       // 늦게 도착한 예전 요청을 버리기 위한 번호

    // ---- v199: 🔇 무음 직접 마이크(Whisper) 모델 준비 상태 ----
    //   설정이 켜져 있는데 모델이 아직 없으면(첫 실행·업데이트 직후) 한 번만 내려받는다 — 받는 동안
    //   여러 번 듣기를 눌러도 같은 다운로드를 겹쳐 시작하지 않는다.
    private val whisperPreloading = AtomicBoolean(false)
    //   '준비 중' 안내는 이 화면에서 한 번만 — 인터넷이 없어 계속 실패해도 누를 때마다 띄우지 않는다
    @Volatile private var whisperPreloadToastShown = false

    // ---- TTS ----
    private var tts: TextToSpeech? = null
    private var ttsReady = false
    private val uttSeq = AtomicInteger(0)
    // 멈추기 횟수 — speak 요청이 화면 스레드에 줄 서 있는 사이에 멈추기를 누르면 그 요청은 버린다
    private val speakStopSeq = AtomicInteger(0)

    // ---- v232 🎧 🎓 유튜브 학습 — 노스피커 내부 오디오 캡처(MediaProjection + AudioPlaybackCapture)
    //  · 요청: "그냥 노스피커로 가야지" — 스피커를 틀지 않고 이어폰을 낀 채로도 영상 소리를 받아
    //    한 문장이 끝나면 자동으로 멈추고 오프라인 Whisper(0원)로 전사 → 번역·문장 기록 노트
    //  · 원가 0원: Deepgram 등 유료 API 는 절대 부르지 않는다 (WhisperEngine 만 쓴다)
    @Volatile private var ytCaptureLang = "auto"
    // v236: 학습 창에서 고른 번역 도착 언어 + 사용자가 등록한 개인 Gemini API 키(있으면 Gemini 2.5 Flash 로 전사·번역, 없으면 Whisper)
    @Volatile private var ytCaptureToLang = ""
    @Volatile private var ytCaptureGemKey = ""

    // ---- v221 🎧 이어폰 모드 PRO · 스테레오 L/R TTS · 🚨 SOS 사이렌 ----
    //  이어폰 모드가 켜진 동안 화면이 꺼져도 onPause 에서 Deepgram 스트림을 끊지 않고 유지한다.
    @Volatile private var earphoneMode = false
    @Volatile private var keepScreenOnRequested = false   // v341 자동 대화 중 화면 켜짐 유지 요청
    @Volatile private var earphoneNoise = true
    @Volatile private var earphoneOutMode = "both"     // both | split
    @Volatile private var earphoneMonitor = true
    // v226 🎧 이어폰 모드 듀얼 스트림 — 화면이 넘긴 두 언어(sl·tl, 예: ko + en)
    @Volatile private var earphoneSl = ""
    @Volatile private var earphoneTl = ""
    @Volatile private var stereoTrack: AudioTrack? = null
    @Volatile private var stereoPlaying = false
    @Volatile private var sirenOn = false
    private var sirenThread: Thread? = null
    @Volatile private var sirenTrack: AudioTrack? = null
    private var sirenPrevAlarmVol = -1
    // ---- v230 🎧 이어폰 모드: 화면 꺼짐 워치독 · 🔔 턴 알림음 ----
    //  · earWatchdogSeq: Deepgram onEnd/TTS onDone 뒤 1.5초 안에 JS 가 다음 startListen 을 부르지 않으면
    //    webView.evaluateJavascript("window.jb230EarKick && window.jb230EarKick()") 로 듣기 루프를 깨운다
    private val earWatchdogSeq = AtomicInteger(0)
    @Volatile private var earCuePlaying = false
    private var earCueTrack: AudioTrack? = null
    private var earCueThread: Thread? = null
    /** v254: 알림음 세대 번호 — 새 알림음이 이전 스레드를 멈출 때 이전 스레드의 finally 가 새 알림음의 earCuePlaying 을 꺼 버리지 않게 */
    @Volatile private var earCueGen = 0
    // ---- v318 🎧 L/R 스테레오 패닝 · AudioDeviceCallback · 자동모드 MediaSession · 10초 무음 대기 ----
    @Volatile private var audioDevCb: android.media.AudioDeviceCallback? = null
    private var autoMediaSession: android.media.session.MediaSession? = null
    // ---- v322 🔬 BT/오디오 진단 — 마지막 cueDiag · stereoDiag · pauseMs (읽기 전용 · 기존 오디오 동작 무영향) ----
    @Volatile private var diagCueCount = 0
    @Volatile private var diagCue: org.json.JSONObject? = null
    @Volatile private var diagStereo: org.json.JSONObject? = null
    @Volatile private var diagSilencePauseAt = 0L
    @Volatile private var diagPauseDelayMs = -1L
    @Volatile private var diagLastClearMs = -1L
    @Volatile private var diagSpeakT0 = 0L
    @Volatile private var diagPlayMs = -1L
    // ---- v323 🎧 자동 모드(A2DP 스테레오) — SCO/HFP 통화 라우팅 완전 차단 (최우선) ----
    //  자동 대화 모드(dialogOn) + 이어폰 연결이면 JS dialogLabel 이 setAutoStereoMode(true) 로 알려 준다.
    //  켜져 있는 동안 earScoKeep() 은 false · canUseBluetoothMic()/acquireBluetoothMic() 는 즉시 탈출 · beginListen 은 SCO 링크 대기를 건너뛴다.
    //  (잔존 earphoneMode·earphoneBtMicTest 플래그가 있어도 자동 모드에서는 SCO/HFP 를 쓰지 않는다 — 자동 모드를 끄면 setAutoStereoMode(false) 로 복구)
    @Volatile private var autoStereoNoSco = false
    /* v326 🛡️ 자동 모드(noSco1) SCO 안전장치 — noSco1 인데 통화 라우팅(mode=IN_COMMUNICATION · SCO)이 다시 남으면 주기적으로 정리한다
       (준 제보 2026-12-23: 대기 멜로디가 스테레오↔모노로 왔다 갔다 · 진단값 noSco1 인데 commDev=7 mode=3 scoOn1) */
    private val autoScoGuardRunnable = object : Runnable {
        override fun run() {
            try { if (autoStereoNoSco) autoScoGuardTick("tick") } catch (t: Throwable) { }
            if (autoStereoNoSco) ui.postDelayed(this, AUTO_SCO_GUARD_MS)
        }
    }
    /* ==== v326 🔎 오디오 모드·SCO 변경 추적 (진단) — 어느 호출이 통화 라우팅을 껐다 켰는지 진단 칩 am= 토큰으로 본다 ====
       · amCallN3 = 우리 코드가 MODE_IN_COMMUNICATION(3) 으로 바꿈 횟수 · amCallLast = 마지막 호출이름:무엇
       · amObserve = 실제 am.mode / isBluetoothScoOn 변화 감지 (시스템·다른 앱이 바꿔도 잡힌다) */
    @Volatile private var amCallN3 = 0
    @Volatile private var amCallN = 0
    @Volatile private var amCallSco = 0
    @Volatile private var amCallLast = ""
    @Volatile private var amObsMode = -1
    @Volatile private var amObsSco = false
    @Volatile private var amChgN = 0
    @Volatile private var amChgLast = ""
    /* v330 🛡️ noSco 가드가 통화 라우팅을 정리한 횟수·같은 틱 재시도 횟수·직전 호출원 */
    @Volatile private var amScoGuardN = 0
    @Volatile private var amScoGuardRetry = 0
    @Volatile private var amScoSrc = ""
    private fun amTrack(name: String, what: String) {
        try {
            amCallN++
            if (what == "m3" || what == "m3retry") amCallN3++
            if (what.startsWith("sco") || what.startsWith("dev")) amCallSco++
            amCallLast = name + ":" + what
            Log.i(TAG, "v326 amTrack $name:$what (n=$amCallN m3=$amCallN3 sco=$amCallSco)")
        } catch (t: Throwable) { }
    }
    private fun amObserve(am: AudioManager?, src: String) {
        if (am == null) return
        try {
            val m = am.mode
            val s = try { am.isBluetoothScoOn } catch (t: Throwable) { false }
            if (m != amObsMode || s != amObsSco) {
                if (amObsMode != -1) {
                    amChgN++
                    amChgLast = "$src:${amObsMode}→$m" + (if (s != amObsSco) (" sco" + (if (s) 1 else 0)) else "")
                    Log.i(TAG, "v326 amChange ${amChgLast} (n=$amChgN)")
                }
                amObsMode = m
                amObsSco = s
            }
        } catch (t: Throwable) { }
    }

    // ---- v325 🎵 모노 대기 음악 · 대기 안내 · Speak 큐 (양쪽 귀 공통 · 미리 합성한 WAV/MP3) ----
    //  · 대기 진입: 멜로디 9% 루프 시작 → 잠시 뒤(1.2초) 차례 언어 안내(멜로디는 3.5% 로 낮춤) → 끝나면 다시 9%
    //  · Speak 큐: 한국어 차례 「차례」 · 그 밖 언어 「Turn」 — 미리 합성한 소리를 즉시 재생 (양쪽 귀 같은 소리)
    //  · v326: 이 폰은 AudioTrack(MODE_STATIC) 재생이 무음이었고 멜로디(MediaPlayer)·TTS 는 잘 들렸다 →
    //          안내·Speak 큐도 MediaPlayer 로 재생한다 (리소스별 MediaPlayer 를 prepare 상태로 캐시 · 준비 안 되면 즉시 생성)
    @Volatile private var pauseMusic: MediaPlayer? = null
    /* v423 ①: 하단 3버튼 내비게이션 바 몰입형 숨김 + 시스템 바 색(가게 테마 색) */
    @Volatile private var immersiveNavOn = false
    /* v434 169: 절전/대기 화면(#v431Oled)이 켜져 있으면 상태바·내비게이션 바까지 검정(#000000)으로 칠한다 */
    @Volatile private var powerSaveOverlayOn = false
    @Volatile private var themeColorHex = "#2563EB"   /* v423 ①: 첫 프레임부터 가게 테마 파랑 — 검은 상태바/내비바 방지 */
    private val pauseMusicLock = Any()
    @Volatile private var pauseSeq = 0
    private val voiceClipLock = Any()
    private val clipPlayers = HashMap<Int, MediaPlayer>()         // v326: resId → prepare 해 둔 MediaPlayer (재사용 · pause + seekTo(0) 로 정지)
    @Volatile private var voiceClipPlayer: MediaPlayer? = null    // v326: 지금 재생 중인 클립 플레이어
    @Volatile private var voiceClipGen = 0
    @Volatile private var voiceClipOnEnd: (() -> Unit)? = null
    @Volatile private var voiceClipPauseGuide = false   // v336: 지금 재생 중인 클립이 pauseBegin 대기 안내인지
    private val clipCache = HashMap<Int, WavPcm?>()
    private val clipCacheLock = Any()
    @Volatile private var clipsPreloaded = false
    @Volatile private var diagSpeakCueLang = ""
    @Volatile private var diagSpeakCueDurMs = -1L
    @Volatile private var diagSpeakCueLatMs = -1L
    @Volatile private var diagPauseGuideLang = ""
    @Volatile private var diagPauseGuideLeadMs = -1L
    @Volatile private var diagPauseGuideDurMs = -1L

    // ---- v237 📱 이어폰 모드(폰 마이크 기본) 값 + 📞 통화 시 자동 일시정지 → 통화 종료 후 자동 재개 ----
    //  · v326: 테스트 튜닝 패널(modules/v326-tune-panel.js) 복원 — 자동 대화(폰 마이크)·이어폰(폰 마이크) 공통
    //    · v330: 옛 v256 기본값 복원 — 증폭 1.8x · 문턱 -42dB · 게이트 ON · 1,300ms (v326 의 1.0x · -56dB 에서 되돌림)
    //    · v332: 조기 확정 완화 — 증폭 3.2x · 문턱 -46dB · 게이트 ON · 1,000ms (준 님 08:00 확정)
    //    · 👖 주머니 모드(이어폰 마이크 SCO)는 DeepgramSpeech 의 SCO_FIXED_* 고정값(1.0x · -26dB · 700ms · AGC 끄기)을 따로 쓴다
    @Volatile private var earTuneGain = 3.2
    @Volatile private var earTuneGateOn = true
    @Volatile private var earTuneFloorDb = -46.0
    @Volatile private var earTuneEndpointMs = 1000
    // v239 🎧 이어폰 마이크로 듣기 (테스트 · 기본 OFF) — 이어폰 모드에서만 SCO(이어폰 마이크)로 듣는다 (주머니 모드용)
    @Volatile private var earphoneBtMicTest = false
    // v243 📵 이어폰 마이크만 사용 (기본 OFF) — SCO 가 3초 무음이어도 폰 본체 마이크로 넘어가지 않는다 (주머니 모드에서 폰 마이크 입력 차단)
    @Volatile private var earphoneBtOnly = false
    // v256 🔇 이어폰 마이크(SCO) 자동 증폭(AGC)은 영구히 끈다 (v254 토글·JsBridge 제거)
    // v248 🔒 켜놓기 전용 대기시간 — v254 부터 1,300ms 고정 (JS v248KeepSilenceMs() → setKeepSilenceMs(1300), 테스트 슬라이더 제거)
    //   · 켜놓기 세션만 Deepgram endpointing 최소 1,500ms 를 건너뛰고 이 값을 그대로 쓴다 (자동 대화·수동은 종전 그대로)
    @Volatile private var keepListenActive = false
    @Volatile private var keepSilenceMs = 1300
    /* v286 ✨ AI 튜터 음성인식 — DeepgramSpeech 를 튜터용 1.4초 말 끝 대기로 쓰는 중인지 */
    @Volatile private var tutorListenActive = false
    @Volatile private var tutorSilenceMs = 1400
    /* v306 🎤 AI 튜터 기본 음성인식 — 무료·본인 키 사용자는 폰 내장 SpeechRecognizer 우선 (Deepgram 비용 방어) */
    @Volatile private var tutorBasicActive = false
    @Volatile private var beechatVoiceBasic = false   // v379 ⑤: BeeChat 음성 타이핑은 0원 기기 인식기 고정 (Deepgram/Soniox 금지)
    // v246 🎧 블루투스 "근처 기기"(BLUETOOTH_CONNECT) 권한이 없을 때 묻는 간격 — 이어폰 루프는 400ms 마다 다시 부르므로 몇 초에 한 번만 묻는다
    @Volatile private var btPermAskedAt = 0L
    @Volatile private var contactsPermAsked = false   // v375: 주소록 권한을 한 번 물었는지
    // v241 🎧 이어폰 마이크(SCO) 자동 폴백 — SCO 입력이 3초 동안 무음이면 잠시(2분) 폰 본체 마이크로 듣는다
    @Volatile private var scoBlockedUntil = 0L
    //  · 📞 통화 감지: READ_PHONE_STATE 권한을 새로 요구하지 않고 AudioManager.getMode() 폴링
    //    (+ 이미 권한이 있으면 TelephonyManager.callState · AudioFocus LOSS_TRANSIENT/LOSS) 으로 판단한다
    //  · 통화 중이면 earphonePausedByCall=true → Deepgram.cancel() · TTS 중지 · 워치독 재시도 금지
    //  · MODE_NORMAL 로 돌아온 뒤 약 600ms 안정화하면(earphoneMode 가 여전히 켜져 있으면) 자동으로 듣기 재개
    @Volatile private var earphonePausedByCall = false
    private var earCallStableSince = 0L
    @Volatile private var earCallWatchOn = false
    private val earCallWatchRunnable = object : Runnable {
        override fun run() {
            if (!earphoneMode || !earCallWatchOn) { earCallWatchOn = false; return }
            val calling = isCallActiveNow()
            if (calling) {
                earCallStableSince = 0L
                pauseEarphoneForCall("call-poll")
            } else if (earphonePausedByCall) {
                val now = SystemClock.uptimeMillis()
                if (earCallStableSince == 0L) {
                    earCallStableSince = now
                } else if (now - earCallStableSince >= EARPHONE_CALL_RESUME_SETTLE_MS) {
                    resumeEarphoneAfterCall("call-ended")
                }
            }
            if (earphoneMode && earCallWatchOn) ui.postDelayed(this, EARPHONE_CALL_POLL_MS)
        }
    }

    // ---- v243 📴 화면 꺼짐 이어폰 파이프라인 펄스 ----
    //  · 화면이 꺼지면 WebView 가 JS 타이머(setTimeout)를 얼려 220ms 문장 마감 디바운스·다음 듣기 예약이
    //    화면을 켤 때까지 멈춘다 (준 제보 2026-12-19: "폰을 화면을 다시 켜면 얘기했던 목소리가 변한 번역이 돼")
    //  · 이어폰 모드가 켜진 동안 1.5초마다 window.jb243EarPulse() 를 직접 불러(타이머 없이 실행)
    //    남은 문장이 있으면 바로 commit · 다음 듣기가 안 걸렸으면 바로 v221EarListen 하게 민다
    @Volatile private var earPulseOn = false
    private val earPulseRunnable = object : Runnable {
        override fun run() {
            if (!earphoneMode || !earPulseOn) { earPulseOn = false; return }
            if (!earphonePausedByCall) {
                try {
                    webView.evaluateJavascript("try{window.jb243EarPulse&&window.jb243EarPulse()}catch(e){}", null)
                } catch (t: Throwable) {
                    Log.w(TAG, "v243 이어폰 펄스 호출 실패: ${t.message}")
                }
            }
            if (earphoneMode && earPulseOn) ui.postDelayed(this, EARPHONE_PULSE_MS)
        }
    }

    // ---- v177: 자동 대화 모드 비프음 억제 · 읽기↔마이크 동시 금지 ----
    //  준 요청(2026-12-17)
    //   ① "자동 대화 모드가 5초마다 꺼졌다 켜졌다 하면서 비프음이 계속 나요"
    //      · 구글 인식기는 '이어 듣기'에서 무음이 이어지면 스스로 인식기를 다시 걸고, 그때마다 '띠' 소리를 낸다
    //      · 화면이 setAutoQuiet(true) 로 알려 준 동안에는 인식기를 걸기 직전 소리 스트림을 잠깐 0 으로
    //        내렸다 되돌려 그 소리를 지운다 (읽어 주는 중에는 절대 건드리지 않는다)
    //   ⑤ 스피커 에코 — 읽는 동안에는 인식기를 새로 걸지 않고, 읽기가 끝난 뒤에도 잠깐(350ms) 쉰다
    //      v180: 1초로 늘리고, 방금 읽은 문장과 같은 말이 마이크로 들어오면 에코로 보고 버린다(2중 필터)
    @Volatile private var autoQuiet = false          // 자동 대화 모드 = 비프음 억제
    @Volatile private var ttsBusy = false            // 지금 읽어 주는 중 (마이크를 열지 않는다)
    @Volatile private var ttsEndedAt = 0L            // 마지막 읽기가 끝난 시각 (SystemClock.uptimeMillis)
    @Volatile private var ttsEchoText = ""           // v180: 방금 읽어 준 문장(공백·문장부호 제거·소문자)
    @Volatile private var ttsEchoAt = 0L             // v180: 그 읽기가 끝난 시각
    private var listenReqSeq = 0                     // 듣기 요청 번호 — 늦게 도착한 시작을 버린다
    // v197: 자동 대화 모드에서 인식기 '띠' 소리를 지우려고 음량을 0으로 내렸다 되돌리던 장치는 없앴다.
    //   준 제보(2026-12-18 영상 1000031974): 자동모드에서 삼성 미디어 음량 막대(♪)) 가 0으로 내려갔다
    //   다시 올라왔다 — 미디어·시스템·알림 어느 음량 스트림도 이제 건드리지 않는다 (quietRecognizerBeep 은 no-op).

    // ---- v159: 🎙️ 오프라인 음성 녹음기 ----
    //  준 요청(2026-12-16): "낙서장이랑 녹음기 넣자" → filesDir/voice_recs/rec_YYYYMMDD_HHmmss.m4a
    //  기기 안 폴더에만 쓰므로 인터넷·유심·외부 저장소 권한 없이 동작한다
    private var rec: MediaRecorder? = null
    private var recFile: File? = null
    private var recStartedAt = 0L
    private var recNameLast = ""
    private var recPlayer: MediaPlayer? = null
    private var recPlayingName = ""

    // ---- 음성인식 ----
    // 1순위: 구글 온라인 SpeechRecognizer (인터넷이 될 때 — 한국어·태국어 정확도)
    // 2순위: whisper.cpp (Whisper base, 비행기 모드·오프라인) — WhisperSpeech
    private var speech: WhisperSpeech? = null
    // v201: ⚡ 직접 마이크 + Deepgram Nova-3 (무음·고성능) — 구글 인식기를 거치지 않는다
    private var deepgramSpeech: DeepgramSpeech? = null
    // v349 🆓 무료 등급 — JS 가 setTier("free") 로 알려 주면 공용 Deepgram(과금)을 건너뛰고 기기 인식기로 듣는다
    @Volatile private var freeTierNoDeepgram = false
    private var recognizer: SpeechRecognizer? = null
    // v200: 지금 만든 인식기가 온디바이스 인식기(createOnDeviceSpeechRecognizer)인지
    private var recognizerOnDevice = false
    // v200: 이번 세션(앱 실행)에서 온디바이스 인식기가 실패·미지원으로 표준 인식기로 넘긴 언어들
    private val onDeviceSrFailedLangs = mutableSetOf<String>()
    private var srGeneration = 0
    // v177: 지금 듣기가 실제로 걸려 있는지 (읽기가 시작되면 그 자리에서 닫는다 — 스피커 에코 방지)
    @Volatile private var srActive = false
    // 지금 듣기 설정 (이어 듣기 중 "말이 없음"일 때 구글 인식기를 다시 걸기 위해 기억해 둔다)
    private var srLangTag: String = "ko-KR"
    private var srContinuing = false
    private var srWantInterim = false
    // v111: 마이크 권한이 있는데도 구글 인식기가 안 잡히거나(service-not-allowed) 권한·서버·네트워크·
    // MIUI ERROR_CLIENT 로 실패하면, 이번 세션은 whisper 로 듣는다 (매 턴 인식기 실패를 기다리지 않게).
    @Volatile private var recognizerUnavailable = false
    private var recognizerFails = 0
    // 페이지가 고른 대기속도(ms) — 구글 인식기 무음 판정에도 같이 쓴다 (v110)
    @Volatile private var whisperSilenceMs = 700   // v152: 기본 대기 0.7초
    private var micAsked = false
    private var micDenied = false

    // ---- 웹 페이지가 부르는 카메라·마이크 (getUserMedia) ----
    private var pendingMediaRequest: PermissionRequest? = null

    // ---- 웹 페이지의 GPS (navigator.geolocation) — 오른쪽 언어를 현지 국가 언어로 맞출 때 ----
    private var pendingGeoRequest: GeolocationPermissions.Callback? = null
    private var pendingGeoOrigin: String? = null
    private var locAsked = false
    private var locDenied = false
    private var locRequestInFlight = false   // v387: 위치 권한 요청이 실제로 진행 중인지 (재설치 직후 prompt 가 영원히 안 끝나는 문제 방지)

    // ---- 웹 페이지의 <input type="file"> (📷 카메라 번역 · 🖼️ 사진) ----
    private var filePathCallback: ValueCallback<Array<Uri>>? = null
    private var cameraOutputUri: Uri? = null
    // v179: 카메라가 찍은 원본 파일 경로 — 축소 뒤 원본 임시 파일을 지우기 위해 기억한다 (재생성 되살리기)
    private var cameraOutputPath: String? = null
    // v140: 📷 사진찍기 — 카메라 권한을 물어보는 동안 "이 요청이 사진찍기였다" 를 기억해 둔다.
    //   (권한 대화상자에 답이 오면 그때 카메라 앱을 연다 — 예전에는 권한 없이 바로 열어 앱이 꺼졌다)
    private var pendingCameraChooser = false
    // v190: 📷 카메라 직통 — 찍은 사진이 페이지 <input> change 로 안 돌아와도(콜백 유실·null) 앱이 직접 밀어 넣는다.
    //   shrinkCameraShot 이 만든 가벼운 JPEG 경로를 기억해 두었다가, 800ms 뒤에도 페이지가 사진을 못 받았으면
    //   base64 dataURL 로 window.jbFallbackCamShot() 에 넘긴다. 더 새로운 촬영이 오면 옛 예약은 스스로 물러난다(seq).
    @Volatile private var lastSmallShotPath: String? = null
    @Volatile private var camFallbackSeq = 0

    // ---- v189 🩺 최근 동작 기록(사진 → AI → 화면 순서) ----
    //   "사진 확인을 누르면 앱이 꺼져요" 처럼 재현이 안 되는 제보를 잡으려면, 꺼지기 **직전까지 무엇을 했는지**가
    //   남아 있어야 한다. 마지막 80줄만 메모리와 filesDir/jb_trace.txt 에 남긴다 (앱 서랍의 🐛 버튼이 이걸 복사한다).
    //   ⚠️ 이 기록은 원인을 찾는 데만 쓴다 — 화면·동작은 건드리지 않는다.
    private val traceLines = java.util.ArrayDeque<String>()
    private val traceLock = Any()
    @Volatile private var traceFlushedAt = 0L
    // v189: 렌더러(화면 엔진)가 죽었는데 그 순간 앱이 앞에 없을 때(카메라 앱 등) — 돌아오면 그때 화면을 다시 만든다
    @Volatile private var rendererDeadPending = false

    // ---- 번역 ----
    private val translators = HashMap<String, Translator>()
    private val packState = HashMap<String, String>()   // 언어코드 -> start | ready | failed

    // ---- 블루투스 이어폰 우선 (기본 켜짐: 연결되어 있으면 마이크·스피커를 이어폰으로) ----
    @Volatile private var btPreferred = true
    // v135: 이어폰 마이크(SCO 통화) 라우팅은 '듣는 동안'에만 건다.
    //   앱을 켜 둔 내내 MODE_IN_COMMUNICATION 을 걸어 두면 이어폰이 HFP 통화 모드로 붙잡혀
    //   A2DP 음악이 계속 멈춘다 — 그래서 평소에는 MODE_NORMAL 로 두고, 듣기 시작할 때만 켠다.
    @Volatile private var btSessionActive = false      // 지금 이어폰 통화(SCO) 라우팅이 걸려 있는지
    @Volatile private var btKeepSession = false        // 자동 대화·AI 음성 대화: 턴 사이에도 유지 (페이지가 알려 준다)
    // v143: 이번 듣기에서 이어폰 마이크를 '새로' 켰는지 (cold start) — 그러면 SCO 링크가 실제로
    //   열릴 때까지 기다린 뒤에 '듣는 중'을 켠다 (앞 몇 단어가 잘려 나가던 문제).
    @Volatile private var btColdStart = false
    // ---- v135: 오디오 포커스 ----
    //  자동 대화·AI 음성 대화에서는 AUDIOFOCUS_GAIN 으로 다른 앱의 음악을 확실히 멈춰 두고(음악 공존 없음),
    //  v148: 수동 번역(듣기·일반 읽어 주기)은 포커스를 아예 잡지 않는다 — 이어폰 음악이 계속 나온다.
    //  여행 비서 AI 설명만 AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK 으로 배경 음악을 살짝 숙인다(duckRequest).
    private var focusRequest: AudioFocusRequest? = null
    @Volatile private var focusHeld = false
    private var focusKind = 0                          // 0 없음 · 2 상시(자동 대화·AI 음성 대화) · 3 v330 자동+이어폰 MediaSession(이어폰 버튼·음악 제어)
    // v148: 덕킹(살짝 숙임) 포커스 — AI 설명 읽는 동안만
    private var duckRequest: AudioFocusRequest? = null
    @Volatile private var duckHeld = false
    // v148: 번역기 목소리 키우기 (LoudnessEnhancer) — TTS 출력 세션에만 거는 이 앱 전용 증폭
    private var loudness: LoudnessEnhancer? = null
    private val focusListener = AudioManager.OnAudioFocusChangeListener { change ->
        if (change == AudioManager.AUDIOFOCUS_LOSS) {
            // 전화 등 다른 앱이 가져갔다 — 표시만 내리고, 다음 듣기에서 다시 요청한다
            focusHeld = false
            focusKind = 0
        }
        /* v237 📞 통화 등으로 오디오를 빼앗기면(AUDIOFOCUS_LOSS_TRANSIENT · AUDIOFOCUS_LOSS) 이어폰 모드를 일시정지 */
        if ((change == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT || change == AudioManager.AUDIOFOCUS_LOSS) && earphoneMode) {
            pauseEarphoneForCall(if (change == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) "audiofocus-transient" else "audiofocus-loss")
        }
    }

    companion object {
        // v435 ✈️ 공항 지오펜스 리시버가 살아 있는 MainActivity 로 EXIT 를 넘길 때 쓴다
        @JvmStatic var instance: MainActivity? = null
        // v435 ✈️ 공항 도착 택시 도우미 위치 권한 — 사용자가 설정에서 기능을 켤 때만 묻는다
        const val REQ_AIRPORT_FG = 5301
        const val REQ_AIRPORT_BG = 5302
        const val REQ_MIC = 1001
        const val REQ_MEDIA = 1002
        const val REQ_YT_AUDIO_PERM = 1004   // v232 🎧 내부 오디오 캡처용 RECORD_AUDIO 런타임 권한
        const val REQ_YT_CAPTURE = 3006      // v232 🎧 MediaProjection 화면/오디오 캡처 동의
        // v264: 🎓 유튜브 학습 화면 노출 잠금 — Google Play 출시 버전에서는 false (화면·코드는 유지, true 로 바꾸면 다시 켜짐)
        const val JB_YT_STUDY_ENABLED = false
        const val REQ_BT = 2002
        // v246 🎧 블루투스 "근처 기기" 권한을 다시 묻는 최소 간격 (ms) — 권한 창이 떠 있는 동안 반복해서 묻지 않는다
        const val BT_PERM_ASK_GAP_MS = 8000L
        // v179: 🔔 숙소 막차 출발 1시간 전 알림 (AlarmManager + NotificationCompat)
        const val REQ_LT_ALARM = 1801
        // v202: 🔒 여백·신분증 잠금 — 기기 화면 잠금(비밀번호·패턴) 확인 창
        const val REQ_PASS_UNLOCK = 2021
        const val LT_ALARM_REQ_CODE = 17901
        const val LT_NOTIF_ID = 17902
        const val LT_CHANNEL_ID = "jb_last_train_alarm"
        const val ACTION_LT_ALARM = "com.junseongwon.translatorvoice.action.LAST_TRAIN_ALARM"
        // v135: 이어폰 통화(SCO) 링크가 열릴 때까지 녹음을 조금 미룬다 (무음 PCM 방지)
        // v143: 150ms 로는 링크가 열리기 전에 '듣는 중'을 켜서 앞 단어가 잘렸다 — 실제 링크를 기다린다
        //   · BT_SCO_WAIT_MS   : 새로 이어폰 마이크를 켠 턴, 통신 장치가 붙을 때까지 폴링하는 최대 시간
        //   · BT_SCO_POLL_MS   : 그 폴링 간격
        //   · BT_STABILIZE_MS  : 링크가 붙은 뒤 한 번 더 주는 안정화 시간 (첫 음절이 잘리지 않게)
        //   · BT_SETTLE_MS     : 블루투스 중 인식기를 destroy 한 뒤 새 인스턴스를 만드는 간격
        const val BT_SCO_WAIT_MS = 850L
        const val BT_SCO_POLL_MS = 50L
        // v226 🎧 이어폰 스테레오 L/R 재생 소프트 게인 — 일반 TTS 와 체감 음량을 맞춘다 (1.35배 · 클리핑 클램프)
        // v321: 1.35배는 클리핑·깨짐을 유발해 안전한 1.0배로 조정 (원준성 님 v320 실청감 "음성이 깨져")
        const val STEREO_SOFT_GAIN = 1.0f
        /* v325 🎵 모노 대기 음악 — 최대의 8~10% 로 작게 · 안내 멘트 동안은 살짝 낮춘다 (3.5%) */
        const val PAUSE_MUSIC_VOL = 0.09f
        const val PAUSE_MUSIC_DUCK = 0.035f
        const val PAUSE_GUIDE_LEAD_MS = 0L   // v332: 1.2초 텀 제거 — 마이크가 닫힌 직후 바로 대기 안내 멘트
        const val PAUSE_CLIP_GAIN = 1.0f
        const val SPEAK_CUE_GAIN = 1.0f
        /** v326 🛡️ 자동 모드(noSco1)에서 통화 라우팅이 다시 켜졌는지 확인하는 간격 — 모노↔스테레오 왔다갔다 방지 */
        /* v328: 반복 가드 1000 → 400ms (시스템이 SCO/통화 모드를 다시 켜는 걸 더 빨리 정리) */
        const val AUTO_SCO_GUARD_MS = 400L
        /** v232 🎧 이어폰 모드 — 항상 폰 본체 마이크 + 고음질 A2DP 스테레오 (SCO 를 아예 안 켜 음질이 왔다갔다하지 않는다) */
        const val EARPHONE_A2DP_SWITCH_MS = 0L
        /** v243: 📴 화면 꺼짐 JS 타이머 정지 우회 — 1.5초마다 window.jb243EarPulse() 펄스 간격 */
        const val EARPHONE_PULSE_MS = 1500L
        /** v230: 화면이 꺼져 JS 타이머가 멈췄을 때 Kotlin 이 다음 듣기 루프를 깨우는 워치독 간격 */
        const val EARPHONE_WATCHDOG_MS = 1500L
        /** v230: 🎧 이어폰 모드 문장 끝 대기 최소값 — v232: 1450 → 950ms (Deepgram endpointing 이 이미 침솔을 기다렸다) */
        const val EARPHONE_MIN_SILENCE_MS = 950L
        /** v237 📞 통화 감지 폴링 간격 · 통화가 끝난 뒤 자동 재개까지의 안정화 시간 */
        const val EARPHONE_CALL_POLL_MS = 500L
        const val EARPHONE_CALL_RESUME_SETTLE_MS = 600L
        /** v241 🎧 이어폰 마이크(SCO)가 3초 동안 무음이면 이 시간 동안 폰 본체 마이크로 자동 전환 */
        const val SCO_FALLBACK_MS = 120_000L
        /** v230: 이어폰 모드 문장 끝 대기 최대값 */
        const val EARPHONE_MAX_SILENCE_MS = 2500L
        const val BT_SETTLE_MS = 220L
        const val BT_STABILIZE_MS = 250L
        const val SR_REUSE_MS = 90L
        // v180: 읽기가 끝난 뒤 마이크를 다시 열기까지 최소 대기 — 스피커 잔향을 받아 적지 않는다
        //   v198: 1000 → 1500ms — 삼성 TTS 스피커 꼬리가 onDone 뒤에도 1초 넘게 남아 두 번 읽혔다
        const val TTS_MIC_GAP_MS = 1500L
        /** v327 ⏱️ 자동 대화 + 이어폰(폰 마이크 · A2DP 스테레오 — autoStereoNoSco) 은 이어폰 소리가 폰 마이크로 돌아오지 않으므로
         *   TTS 가 끝난 뒤 마이크를 여는 대기를 줄인다 (스피커 1500 유지 · v328: 600→1000ms "순서 바뀜이 너무 빨라졌어. 숨 돌릴 여유가 없어.") */
        const val AUTO_EAR_TTS_MIC_GAP_MS = 1000L
        /** v232: 🎧 이어폰 모드는 폰 스피커 울림이 없으므로 TTS 뒤 마이크 대기를 250ms 로 짧게 (문장 간 15초 지연 수정) */
        const val EARPHONE_TTS_MIC_GAP_MS = 250L
        /** v332 🔇 TTS 재생 직후 최소 에코 꼬리 가드(ms) — 이 동안 PCM 을 Deepgram 으로 보내지 않는다 (핸즈프리 자체 에코 차단) */
        const val EARPHONE_TTS_ECHO_TAIL_MS = 350L
        /** v233 🌐 인앱 브라우저 자동 번역 — WebView 안에서 도는 스크립트 (onPageFinished 마다 evaluateJavascript 로 주입).
         *  · TreeWalker 로 화면의 텍스트 노드를 모아 8개씩 JbTrBridge.translateBatch(JSON, tl) 로 번역 → nodeValue 치환
         *  · 원문은 노드의 __jbTrSrc · 부모의 data-jb-orig 에 기억해 두고, OFF 로 바꾸면 그대로 되돌린다
         *  · SCRIPT/STYLE/NOSCRIPT/TEXTAREA/CODE/PRE/OPTION · contenteditable · translate="no" 는 건드리지 않는다
         *  · MutationObserver 로 동적 로딩(SPA) 글자도 500ms 디바운스로 따라 번역한다 */
        private const val V233_TR_JS = """(function(){
  try{
    var W = window;
    if(W.__jbTrInstall) return;
    W.__jbTrInstall = true;
    var ST = W.__jbTrState = { on:true, tl:'ko', obs:null, timer:null, applying:false };
    function hasLetters(s){ return /[A-Za-z\u00C0-\uFFFF]/.test(s); }
    /* v374: 공항 IATA 코드(PUS·ICN·BKK·CEB…)는 3글자 대문자라도 번역하지 않는다 — PUS→'고름' 오번역 방지 */
    function isIataCode(s){
      var t = String(s || '').trim();
      if(/^[A-Z]{3}$/.test(t)) return true;
      if(/^[A-Z]{3}(?:\s*[\/\-~→·,]\s*[A-Z]{3})+$/.test(t)) return true;
      return false;
    }
    function ensureTrCss(){
      try{
        if(document.getElementById('jbtr-v374-css')) return;
        var st = document.createElement('style'); st.id = 'jbtr-v374-css';
        st.textContent = '[data-jb-tr="1"]{overflow-wrap:anywhere !important;word-break:break-word !important;line-height:1.28 !important;max-width:100% !important}'
          + '[data-jb-tr="1"].jb-tr-shrink{font-size:0.84em !important;letter-spacing:-0.01em !important;white-space:normal !important}'
          + '[data-jb-tr="1"].jb-tr-tiny{font-size:0.74em !important;white-space:normal !important;display:inline-block;max-width:100%}';
        (document.head || document.documentElement).appendChild(st);
      }catch(eCss){}
    }
    function skipTextNode(n){
      try{
        var el = n.parentNode;
        if(!el || el.nodeType !== 1) return true;
        var tag = String(el.tagName || '').toUpperCase();
        if(tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT' || tag === 'TEXTAREA' || tag === 'CODE' || tag === 'PRE' || tag === 'OPTION') return true;
        try{ if(el.isContentEditable) return true; }catch(e0){}
        try{ if(el.closest && el.closest('script,style,noscript,textarea,code,pre,option,[contenteditable="true"],[translate="no"],.notranslate')) return true; }catch(e1){}
      }catch(e2){ return true; }
      return false;
    }
    function collect(){
      var out = [];
      try{
        if(!document.body) return out;
        var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
        var n;
        while((n = w.nextNode())){
          var v = n.nodeValue;
          if(!v) continue;
          var s = String(v).trim();
          if(s.length < 2 || s.length > 1500) continue;
          if(!hasLetters(s)) continue;
          if(isIataCode(s)) continue;
          if(n.__jbTrOut != null && n.nodeValue === n.__jbTrOut) continue;
          if(skipTextNode(n)) continue;
          out.push(n);
        }
      }catch(e){}
      return out;
    }
    function applyChunk(list){
      if(!list.length) return;
      ST.applying = true;
      try{
        var texts = [];
        for(var i=0;i<list.length;i++) texts.push(String(list[i].nodeValue).trim());
        var raw = null;
        try{ if(W.JbTrBridge && W.JbTrBridge.translateBatch) raw = W.JbTrBridge.translateBatch(JSON.stringify(texts), ST.tl); }catch(e0){ raw = null; }
        var res = [];
        try{ res = JSON.parse(raw || '[]'); }catch(e1){ res = []; }
        for(var k=0;k<list.length;k++){
          var n = list[k];
          if(!n || !res || typeof res[k] !== 'string' || !res[k]) continue;
          var orig = String(n.nodeValue);
          var src = orig.trim();
          var tr = String(res[k]).trim();
          if(!tr || tr === src) continue;
          var pos = orig.indexOf(src);
          var pre = pos > 0 ? orig.substring(0, pos) : '';
          var post = pos >= 0 ? orig.substring(pos + src.length) : '';
          n.nodeValue = pre + tr + post;
          n.__jbTrSrc = orig;
          n.__jbTrOut = n.nodeValue;
          try{ if(n.parentNode && n.parentNode.setAttribute) n.parentNode.setAttribute('data-jb-orig', src); }catch(e2){}
          /* v374: 번역문이 원문보다 길면 작은 글씨·줄바꿈 허용으로 좁은 칸 겹침(오후 9시 15분·여행 시간 4.5시) 방지 */
          try{
            if(n.parentNode && n.parentNode.setAttribute){
              n.parentNode.setAttribute('data-jb-tr', '1');
              if(tr.length > src.length * 1.9 && src.length <= 10) n.parentNode.classList.add('jb-tr-tiny');
              else if(tr.length > src.length * 1.35) n.parentNode.classList.add('jb-tr-shrink');
            }
          }catch(eLen){}
        }
      }catch(e3){} finally { ST.applying = false; }
    }
    function work(){
      if(!ST.on) return;
      var all = collect();
      if(!all.length) return;
      var idx = 0;
      function step(){
        try{
          if(!ST.on || idx >= all.length) return;
          var chunk = all.slice(idx, idx + 8);
          idx += 8;
          applyChunk(chunk);
          if(idx < all.length) setTimeout(step, 40);
        }catch(e){}
      }
      step();
    }
    function schedule(){
      if(!ST.on) return;
      try{ if(ST.timer) clearTimeout(ST.timer); }catch(e){}
      ST.timer = setTimeout(function(){ ST.timer = null; try{ work(); }catch(e){} }, 500);
    }
    function restore(){
      try{
        var w = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT, null, false);
        var n; var arr = [];
        while((n = w.nextNode())){ if(n.__jbTrSrc != null) arr.push(n); }
        for(var i=0;i<arr.length;i++){
          try{ if(arr[i].__jbTrOut == null || arr[i].nodeValue === arr[i].__jbTrOut) arr[i].nodeValue = arr[i].__jbTrSrc; }catch(e1){}
          try{ if(arr[i].parentNode && arr[i].parentNode.removeAttribute) arr[i].parentNode.removeAttribute('data-jb-orig'); }catch(e2){}
          try{ arr[i].__jbTrOut = null; }catch(e3){}
        }
      }catch(e){}
    }
    function observe(){
      try{
        if(ST.obs) return;
        ST.obs = new MutationObserver(function(muts){
          if(ST.applying || !ST.on) return;
          for(var i=0;i<muts.length;i++){
            var m = muts[i];
            if(m.type === 'characterData' && m.target && m.target.__jbTrOut != null && m.target.nodeValue === m.target.__jbTrOut) continue;
            schedule(); break;
          }
        });
        ST.obs.observe(document.documentElement || document.body, { childList:true, subtree:true, characterData:true });
      }catch(e){}
    }
    function stop(){
      ST.on = false;
      try{ if(ST.timer) clearTimeout(ST.timer); ST.timer = null; }catch(e){}
      try{ if(ST.obs) ST.obs.disconnect(); ST.obs = null; }catch(e){}
      restore();
    }
    function start(tl){
      if(tl) ST.tl = String(tl);
      ST.on = true;
      ensureTrCss();
      observe();
      schedule();
    }
    W.jbTrSet = function(onFlag, tl){
      try{ if(onFlag) start(tl); else stop(); }catch(e){}
      return !!onFlag;
    };
    if(document.readyState === 'loading'){
      try{ document.addEventListener('DOMContentLoaded', function(){ try{ start(ST.tl); }catch(e){} }); }catch(e){}
    } else { try{ start(ST.tl); }catch(e){} }
  }catch(e){}
})();"""
        // v180: 방금 읽은 문장을 '에코 후보'로 기억하는 시간 · 그 안에서 70% 만 닮아도 에코로 버린다
        //   v198: 3500 → 6000ms — 삼성 인식기 결과가 늦게(최대 6초) 돌아와도 에코를 잡는다
        const val TTS_ECHO_WINDOW_MS = 6000L
        const val TTS_ECHO_GAP_MS = 8000L
        const val TTS_ECHO_SIM = 0.70
        const val TTS_ECHO_SIM_LATE = 0.85
        // v198: 낱말 겹침 50% 이상이면 에코 — "Write or speak here" → "right or speak here" 처럼 잘못 들려도 버린다
        const val TTS_ECHO_WORD_OVERLAP = 0.5
        const val TTS_ECHO_MIN_LEN = 4
        // v197: 비프음 억제용으로 스트림 음량을 내리던 목록은 없앴다 — 음량을 건드리지 않는다
        const val REQ_LOC = 1003
        const val REQ_PICK_FILE = 3001
        const val REQ_TAKE_PICTURE = 3002
        const val REQ_ALBUM = 3003          // v123: 🤖 AI 도우미의 🖼️ 앨범 선택
        const val REQ_CAMERA_PICK = 3004    // v140: 📷 사진찍기 전 카메라 런타임 권한
        const val REQ_V372_PERM = 5201      // v372: 🔐 필수 권한 시트의 1탭 허용(카메라·위치)
        const val REQ_CONTACTS = 5202       // v375: 📞 번역 전화 다이얼 「연락처」 탭 — 주소록 읽기 권한 (탭 진입 시에만)
        const val REQ_ENTRY_PICK = 3005     // v176: 🛂 입국사이트 안의 파일 선택(여권 사진 등)
        // v176: 입국사이트에서 내려받은 파일을 base64 data URL 로 페이지에 넘기는데,
        //   너무 큰 파일(수십 MB PDF)은 WebView JS 문자열 한계에 걸리므로 12MB 넘으면 저장하지 않는다
        const val MAX_ENTRY_FILE_BYTES = 12 * 1024 * 1024
        const val TAG = "TranslatorVoice"
        // v222 👆 이어폰 원터치 차례 바꾸기 — 현재 MainActivity(WebView) 약한 참조
        @Volatile private var earphoneHostRef: java.lang.ref.WeakReference<MainActivity>? = null
        /** v318: 미디어 버튼 디바운스 시각 — onMediaButtonEvent 와 onPlay/onPause 가 겹쳐 와도 한 번만 JS 로 넘긴다 */
        @Volatile private var lastEarKeyAt = 0L
        /** v330 🔎 이어폰 버튼(MediaSession) 진단 — onMediaButtonEvent 수신 횟수 · dispatch 횟수 · 마지막 keyCode · JS 반환('1'/'0'/'-') */
        @Volatile private var earKeyEvN = 0
        @Volatile private var earKeyEvCode = 0
        @Volatile private var earKeyN = 0
        @Volatile private var earKeyCode = 0
        @Volatile private var earKeyRet = "-"
        /** v318: 이어폰 버튼 1번 → JS window.jb316EarKey(keyCode) 우선 (대기 중이면 재개 · 자동모드면 차례 바꾸기) · 없으면 jb222EarphoneSwapTurn */
        @JvmStatic
        fun dispatchEarphoneOneTouch(keyCode: Int) {
            val nowKey = SystemClock.uptimeMillis()
            /* v338: 320 → 150ms — 재개 직후 바로 한 번 더 터치(순서 바꿈)하는 두 번째 입력을 삼키지 않게 */
            if (nowKey - lastEarKeyAt < 150L) return
            lastEarKeyAt = nowKey
            try { earKeyN++; earKeyCode = keyCode; earKeyRet = "-" } catch (t: Throwable) { }
            val act = earphoneHostRef?.get() ?: return
            act.runOnUiThread {
                try {
                    act.webView.evaluateJavascript(
                        "(function(){try{if(typeof window.jb316EarKey==='function') return window.jb316EarKey(" + keyCode + ") ? '1' : '0'; return (window.jb222EarphoneSwapTurn && window.jb222EarphoneSwapTurn(" + keyCode + ")) ? '1' : '0';}catch(e){return '0';}})()",
                        android.webkit.ValueCallback<String> { raw ->
                            try {
                                val r = (raw ?: "").trim().trim('"')
                                earKeyRet = if (r == "1" || r == "true") "1" else "0"
                            } catch (t: Throwable) { }
                        }
                    )
                } catch (t: Throwable) {
                    Log.w(TAG, "v222 이어폰 원터치 JS 전달 실패: ${t.message}")
                }
            }
        }
        /** v232 🎧 내부 오디오 캡처 상태 → 페이지 JS window.jb232YtAudioEvent(kind, detail) */
        @JvmStatic
        fun dispatchYtAudioEvent(kind: String, detail: String) {
            val act = earphoneHostRef?.get()
            if (act == null) {
                /* v244: 호스트가 없으면 이벤트가 JS 에 닿지 못한다 — 그동안은 코드 없는 오류로 보였다 */
                Log.w(TAG, "v244 dispatchYtAudioEvent($kind/$detail): host 없음 — JS 이벤트를 못 보냄")
                return
            }
            act.runOnUiThread {
                try {
                    act.webView.evaluateJavascript(
                        "(function(){try{return (window.jb232YtAudioEvent && window.jb232YtAudioEvent(" +
                            org.json.JSONObject.quote(kind) + "," + org.json.JSONObject.quote(detail) + ")) ? '1' : '0';}catch(e){return '0';}})()",
                        null
                    )
                } catch (t: Throwable) {
                    Log.w(TAG, "v232 캡처 이벤트 JS 전달 실패: ${t.message}")
                }
            }
        }
        /** v232: 문장이 끝난 순간 영상을 즉시 멈춘다 → 페이지 JS window.jb232YtPauseNow() */
        @JvmStatic
        fun dispatchYtAudioPauseNow() {
            val act = earphoneHostRef?.get() ?: return
            act.runOnUiThread {
                try {
                    act.webView.evaluateJavascript(
                        "(function(){try{return (window.jb232YtPauseNow && window.jb232YtPauseNow()) ? '1' : '0';}catch(e){return '0';}})()",
                        null
                    )
                } catch (t: Throwable) {
                    Log.w(TAG, "v232 일시정지 JS 전달 실패: ${t.message}")
                }
            }
        }
        /** v232/v236: 전사(또는 Gemini 전사+번역+단어 뜻) 결과 → 페이지 JS window.jb232YtOnSentence(text, srcLang, translated, wordsJson) */
        @JvmStatic
        fun dispatchYtAudioSentence(text: String, lang: String, translated: String = "", wordsJson: String = "") {
            val act = earphoneHostRef?.get() ?: return
            act.runOnUiThread {
                try {
                    act.webView.evaluateJavascript(
                        "(function(){try{return (window.jb232YtOnSentence && window.jb232YtOnSentence(" +
                            org.json.JSONObject.quote(text) + "," + org.json.JSONObject.quote(lang) + "," +
                            org.json.JSONObject.quote(translated) + "," + org.json.JSONObject.quote(wordsJson) +
                            ")) ? '1' : '0';}catch(e){return '0';}})()",
                        null
                    )
                } catch (t: Throwable) {
                    Log.w(TAG, "v232 전사 JS 전달 실패: ${t.message}")
                }
            }
        }
        /** v236/v249: 전사 결과가 비었거나 타임아웃·오류 — 페이지 JS window.jb232YtSentenceFail(lang, reason) 로 '번역 중' 오버레이를 닫고
         *  이유 코드(E14 빈 전사 · E15 시간 초과 · E16 모델 준비 안 됨)를 같이 넘겨 상태 줄에 표시하게 한다 */
        @JvmStatic
        fun dispatchYtAudioFail(lang: String = "", reason: String = "") {
            val act = earphoneHostRef?.get() ?: return
            act.runOnUiThread {
                try {
                    act.webView.evaluateJavascript(
                        "(function(){try{return (window.jb232YtSentenceFail && window.jb232YtSentenceFail(" +
                            org.json.JSONObject.quote(lang) + "," + org.json.JSONObject.quote(reason) +
                            ")) ? '1' : '0';}catch(e){return '0';}})()",
                        null
                    )
                } catch (t: Throwable) {
                    Log.w(TAG, "v236 전사 실패 JS 전달 실패: ${t.message}")
                }
            }
        }
        // v171: 🫧 플로팅 대기 아이콘 켜짐/꺼짐 (jb_ai_prefs 에 남는다)
        const val KEY_FLOATING_BUBBLE = "floating_bubble_enabled"
        // v194: 설치 뒤 '다른 앱 위에 표시' 권한을 한 번만 물어봤는지 (준 요청 2026-12-18)
        const val KEY_OVERLAY_PROMPTED = "overlay_prompted_v194"
        // v200: 🔇 무음 직접 마이크(Whisper) 우선 토글 — v199 에서 기본 켜짐으로 실험했으나
        //   v200 에서 다시 기본 꺼짐으로 되돌리고 온디바이스 SpeechRecognizer 를 먼저 쓴다.
        //   ⚙️ 설정 토글은 그대로 있어서 원하면 언제든 Whisper 직접 마이크로 들을 수 있다.
        //   v199 의 저장값(whisper_first_v199)을 이어받지 않도록 키를 v200 으로 새로 시작한다.
        const val KEY_WHISPER_FIRST = "whisper_first_v200"
        // v200: 📱 온디바이스(기기 안) SpeechRecognizer 우선 — Android 12(API 31)+ 에서
        //   SpeechRecognizer.createOnDeviceSpeechRecognizer(this) 로 먼저 듣는다 (삼성 '띠리띡'·음량 바 회피 시도)
        //   기본값은 켜짐. ⚙️ 설정에서 끄면 예전 표준(구글) SpeechRecognizer 만 쓴다. (jb_ai_prefs 에 남는다)
        const val KEY_ON_DEVICE_SR = "on_device_sr_v200"
        // v201: ⚡ 무음 고성능 마이크(Deepgram Nova-3) 우선 — 기본 켜짐.
        //   켜져 있고 키가 있으면 구글 SpeechRecognizer 를 아예 걸지 않고 AudioRecord 로 받아
        //   Deepgram 에 한 번 올려 받아 적는다 (삼성 '띠리띡'·OS 음량 바 없음 · 인터넷이 있어야 한다)
        const val KEY_DEEPGRAM_FIRST = "deepgram_first_v201"
        // v201: 사용자가 직접 넣은 Deepgram 키 (없으면 BuildConfig.DEEPGRAM_API_KEY 를 쓴다)
        const val KEY_DEEPGRAM_KEY = "deepgram_api_key"
        // v148: 번역기 목소리(TTS) 증폭 — LoudnessEnhancer 목표 이득(mB). 1000 = +10dB
        //   이어폰으로 듣는 음악을 줄이지 않고 '번역기 목소리만' 크게 들리게 하는 안전한 범위(900~1200)
        const val TTS_BOOST_MB = 1000
        const val APP_HOST = "appassets.androidplatform.net"
        const val PAGE_URL = "https://appassets.androidplatform.net/assets/index.html"
        // v280 🆘 SOS 홈 화면 바로가기 — ShortcutManager.requestPinShortcut (Android 8.0+) · junebee://sos?sos=1 딥링크
        const val EXTRA_SOS_SHORTCUT = "jb_sos_shortcut"
        const val SOS_SHORTCUT_ID = "jb280_sos_shortcut"
        const val SOS_SHORTCUT_URI = "junebee://sos?sos=1"
        // v348 🐝 BeeChat 홈 화면 바로가기 (BeeChatShortcut.kt 사용)
        const val EXTRA_MESSENGER_SHORTCUT = "jb_beechat_shortcut"
        const val MESSENGER_SHORTCUT_ID = "jb348_beechat_shortcut"
        const val MESSENGER_SHORTCUT_URI = "junebee://beechat?pin=1"
        const val MAX_BRIDGE_REPAIRS = 2    // v128: 한 화면에서 다리를 다시 붙이는 최대 횟수
        // v128: 페이지가 보는 다리가 진짜 살아 있는지 (bridge + page 쪽 표시까지) 한 번에 확인
        // v129: 거기에 더해 화면 쪽 부트(2번 스크립트)가 끝까지 실행됐는지(window.__bootDone)까지
        //   본다. 부트가 중간에 JS 오류로 죽으면 다리가 살아 있어도 화면은 무료판(💎 Pro Upgrade)
        //   처럼 굳고 버튼이 먹통이 되므로, 그때도 '끊김'으로 보고 페이지를 다시 띄워 되살린다.
        const val BRIDGE_ALIVE_JS =
            "(function(){ try { return !!(window.AndroidBridge && typeof window.AndroidBridge.ping === 'function' " +
                "&& window.AndroidBridge.ping() === 'ok' && window.AndroidNative && window.AndroidNative.ok " +
                "&& window.__bootDone === true); } catch(e){ return false; } })()"
    }

    // =====================================================================
    //  생명주기
    // =====================================================================

    /**
     * 화면이 상태바 아래까지 그려지는 기기(엣지투엣지)에서 위쪽 로고가 상태바에 가리지 않게
     * 위쪽 여백을 준다. 이미 상태바 아래에서 시작하는 기기에서는 아무것도 하지 않는다.
     */
    private fun applyStatusBarInset() {
        // 첫 레이아웃이 끝난 뒤에 위치를 재야 정확하다 (그 전엔 항상 0,0 으로 보인다)
        webView.viewTreeObserver.addOnGlobalLayoutListener(object : android.view.ViewTreeObserver.OnGlobalLayoutListener {
            override fun onGlobalLayout() {
                try {
                    webView.viewTreeObserver.removeOnGlobalLayoutListener(this)
                } catch (e: Exception) {
                    // 무시
                }
                applyStatusBarInsetNow()
            }
        })
    }

    /**
     * v128: 화면으로 돌아올 때도 한 번 더 확인한다.
     * 백그라운드에서 레이아웃이 다시 잡히면 위 여백이 0 이 되어 상단 로고가 상태바에 가릴 수 있다.
     */
    private fun reapplyStatusBarInset() {
        ui.post { applyStatusBarInsetNow() }
    }

    /**
     * v185(Play targetSdk 36): 엣지투엣지(Android 15+ 강제)에서 상태바·내비게이션 바·노치·키보드만큼
     * WebView 안쪽 여백을 준다. Android 11(API 30)+ 는 WindowInsets 로 정확히 재고,
     * 그 아래 기기는 예전 applyStatusBarInsetNow() 가 상태바만 처리한다.
     */
    /**
     * v299 📐 하단 여백 균일화 — rootFrame 이 내비게이션 바·키보드 높이만큼 WebView 바깥 여백을 주므로
     *   페이지 CSS 의 env(safe-area-inset-bottom) 까지 더해지면 기기마다(갤럭시 제스처 내비 ↔ 샤오미 3버튼 등)
     *   아래 여백이 달라진다. html.jb-native-insets 를 붙여 페이지의 safe-area 가산을 끄고,
     *   재어 둔 인셋(dp)을 --jb-nav-* 로 넘긴다.
     */
    private var lastInsetCssKey = ""
    private fun pushNativeInsetCss(left: Int, top: Int, right: Int, bottom: Int) {
        try {
            val d = resources.displayMetrics.density
            if (d <= 0f) return
            val key = "$left/$top/$right/$bottom"
            if (key == lastInsetCssKey) return
            lastInsetCssKey = key
            val dpL = Math.round(left / d)
            val dpT = Math.round(top / d)
            val dpR = Math.round(right / d)
            val dpB = Math.round(bottom / d)
            val js = "(function(){try{var r=document.documentElement;if(!r)return;" +
                "r.classList.add('jb-native-insets');" +
                "r.style.setProperty('--jb-nav-b','" + dpB + "px');" +
                "r.style.setProperty('--jb-nav-t','" + dpT + "px');" +
                "r.style.setProperty('--jb-nav-l','" + dpL + "px');" +
                "r.style.setProperty('--jb-nav-r','" + dpR + "px');}catch(e){}})()"
            ui.post { try { webView.evaluateJavascript(js, null) } catch (t: Throwable) { } }
        } catch (t: Throwable) {
            Log.w(TAG, "v299 inset css 실패: ${t.message}")
        }
    }

    /** 페이지가 새로 뜬 뒤(rootFrame 에 재어 둔 여백)에도 같은 인셋 CSS 를 다시 넣는다 */
    private fun pushInsetCssFromHost() {
        try {
            val host: View = if (::rootFrame.isInitialized) rootFrame else webView
            lastInsetCssKey = ""
            pushNativeInsetCss(host.paddingLeft, host.paddingTop, host.paddingRight, host.paddingBottom)
        } catch (t: Throwable) { }
    }

    /** v423 ① / v424: 상태바·내비게이션 바 색을 한 곳에서 칠한다.
     *  · Android 15+ edge-to-edge(삼성 One UI 6/7 포함)에서는 statusBarColor 가 무시되므로
     *    rootFrame·decorView 배경(인셋 영역)까지 같은 색으로 칠한다.
     *  · Q(29)+ 시스템 반투명 scrim(contrast enforcement)을 끈다 — 상태바·내비바 위에 회색·검정 막이 덮이던 문제 방지.
     *  · FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS 추가 + FLAG_TRANSLUCENT_* 제거 (구형·One UI 호환) */
    private fun paintSystemBars423(c: Int) {
        try {
            val w = window ?: return
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                try { w.isStatusBarContrastEnforced = false } catch (t0: Throwable) { }
                try { w.isNavigationBarContrastEnforced = false } catch (t1: Throwable) { }
            }
            try {
                w.addFlags(android.view.WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS)
                w.clearFlags(android.view.WindowManager.LayoutParams.FLAG_TRANSLUCENT_STATUS or android.view.WindowManager.LayoutParams.FLAG_TRANSLUCENT_NAVIGATION)
            } catch (t2: Throwable) { }
            try { w.statusBarColor = c } catch (t3: Throwable) { }
            try { w.navigationBarColor = c } catch (t4: Throwable) { }
            try { if (::rootFrame.isInitialized) rootFrame.setBackgroundColor(c) } catch (t5: Throwable) { }
            try { w.decorView.setBackgroundColor(c) } catch (t6: Throwable) { }
            val lum = (0.299 * Color.red(c) + 0.587 * Color.green(c) + 0.114 * Color.blue(c)) / 255.0
            val light = lum > 0.62
            val ctl = WindowCompat.getInsetsController(w, w.decorView)
            try { ctl.isAppearanceLightStatusBars = light } catch (t7: Throwable) { }
            try { ctl.isAppearanceLightNavigationBars = light } catch (t8: Throwable) { }
        } catch (t: Throwable) {
            Log.w(TAG, "v424 시스템 바 색 적용 실패: ${t.message}")
        }
    }

    /** v423 ① → v431 169 → v433: 상단 상태바(시계·배터리)와 하단 3버튼 내비게이션 바를 둘 다 몰입형으로 숨긴다
     *  · BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE 로 위/아래 스와이프 시에만 잠깐 표시
     *  + 첫 프레임부터 상태바·내비게이션 바 색을 가게 테마 색으로 맞춘다(검은 바 방지 · 아이콘 명암 자동)
     *  ★ v433 169 근본 수정 — v431/v432 는 onCreate 에서 이 함수를 딱 한 번만 불렀다.
     *    그 시점에는 창(decorView)이 아직 WindowManager 에 붙기 전이라 API 30+ 의 window.insetsController 가
     *    null 이거나 포커스를 받기 전이라 hide 요청이 그대로 버려졌고, 그 뒤 다시 부르는 곳이 없어
     *    실기기(태블릿 가로)에서 상태바·내비바가 계속 떠 있었다.
     *    → 이제 onCreate · onStart · onResume · onWindowFocusChanged(true) · postDelayed(200ms) ·
     *      인셋 재도착(systemBars visible)마다 같은 요청을 반복하고, API 30+ 는 네이티브
     *      window.insetsController 로 직접 숨긴다. */
    private fun applyImmersiveNavBar423() {
        immersiveNavOn = true
        try { immersiveLastRequestAt = SystemClock.elapsedRealtime() } catch (t0: Throwable) { }
        try {
            val w = window ?: return
            // ① 컷아웃(노치·펀치홀) 영역까지 꽉 채우는 모드 — API 28+
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                try {
                    val lp = w.attributes
                    lp.layoutInDisplayCutoutMode = android.view.WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
                    w.attributes = lp
                } catch (tLp: Throwable) { }
            }
            // ② 시스템 반투명 scrim(대비 강제) 끄기 — API 29+
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                try { w.isStatusBarContrastEnforced = false } catch (tS0: Throwable) { }
                try { w.isNavigationBarContrastEnforced = false } catch (tS1: Throwable) { }
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                try { w.setDecorFitsSystemWindows(false) } catch (t0: Throwable) { }
                /* v433 169: API 30+ 네이티브 InsetsController — 상태바 + 내비게이션 바 둘 다 숨김 */
                try {
                    val ic = w.insetsController
                    if (ic != null) {
                        ic.systemBarsBehavior = android.view.WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                        ic.hide(WindowInsets.Type.statusBars() or WindowInsets.Type.navigationBars())
                    }
                } catch (tIc: Throwable) { }
            }
            val ctl = WindowCompat.getInsetsController(w, w.decorView)
            ctl.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
            /* v431 169: 상태바(시계·배터리) + 내비게이션 바(하단 3버튼) 둘 다 숨김 */
            try { ctl.hide(WindowInsetsCompat.Type.navigationBars() or WindowInsetsCompat.Type.statusBars()) } catch (tH: Throwable) { }
            /* v424: Android 10 이하(API 29-)에서는 WindowInsetsControllerCompat.hide 가 3버튼 내비바에 먹지 않을 수 있어 구형 플래그도 함께 */
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) {
                try {
                    @Suppress("DEPRECATION")
                    w.decorView.systemUiVisibility = (View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or View.SYSTEM_UI_FLAG_LAYOUT_STABLE or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN)
                } catch (tL: Throwable) { }
            }
            try {
                /* v434 169: 절전/대기 화면(#v431Oled)이 켜져 있으면 상태바·내비바까지 검정(#000000)으로 */
                val c0 = if (powerSaveOverlayOn) Color.BLACK else Color.parseColor(themeColorHex)
                paintSystemBars423(c0)
            } catch (t1: Throwable) { Log.w(TAG, "v423 초기 시스템 바 색 적용 실패: ${t1.message}") }
            Log.i(TAG, "v433 169 몰입형 숨김 요청 — 상태바+내비바 + 시스템 바 색(" + (if (powerSaveOverlayOn) "#000000" else themeColorHex) + ")")
        } catch (t: Throwable) {
            Log.w(TAG, "v423 내비게이션 바 숨김 실패: ${t.message}")
        }
    }

    /* v433 169: 재숨김 예약 — 같은 요청이 겹치지 않게 하고, 바가 계속 다시 보이는 기기에서는 간격을 늘려 잦은 재시도를 막는다 */
    private var immersiveLastRequestAt = 0L
    private var immersiveRehidePending = false
    private var immersiveRehideAttempts = 0
    private fun scheduleImmersiveRehide(delayMs: Long = 200L) {
        if (!immersiveNavOn) return
        if (immersiveRehidePending) return
        immersiveRehidePending = true
        val now = try { SystemClock.elapsedRealtime() } catch (t0: Throwable) { 0L }
        val since = now - immersiveLastRequestAt
        val base = if (since >= 0L && since < 600L) (600L - since) + delayMs else delayMs
        try {
            ui.postDelayed({
                try {
                    immersiveRehidePending = false
                    if (immersiveNavOn) applyImmersiveNavBar423()
                } catch (t1: Throwable) { }
            }, if (base < 0L) 0L else base)
        } catch (t: Throwable) { immersiveRehidePending = false }
    }

    /** v433 169: (구형 기기) systemUiVisibility 가 풀려 바가 다시 보이면 재숨김 — API 30+ 는 인셋 리스너가 담당 */
    private fun installImmersiveWatchers() {
        try {
            val dv = window?.decorView ?: return
            @Suppress("DEPRECATION")
            dv.setOnSystemUiVisibilityChangeListener { vis ->
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R && immersiveNavOn) {
                    val hiddenFlags = View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    if ((vis and hiddenFlags) != hiddenFlags) scheduleImmersiveRehide(200L)
                }
            }
        } catch (t: Throwable) { Log.w(TAG, "v433 시스템 UI 감시 실패: ${t.message}") }
    }

    private fun applyEdgeToEdgeInsets() {
        val host: View = if (::rootFrame.isInitialized) rootFrame else webView
        try {
            if (host is ViewGroup) host.clipToPadding = true
            host.setOnApplyWindowInsetsListener { v, insets ->
                var left: Int
                var top: Int
                var right: Int
                var bottom: Int
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                    val ime = insets.getInsets(WindowInsets.Type.ime())
                    if (immersiveNavOn) {
                        /* v433 169: 몰입형으로 바를 숨긴 상태 — systemBars 인셋을 여백으로 밀어 넣지 않는다
                           (스와이프로 잠깐 보일 때 여백이 생겨 화면이 밀리던 문제 방지 · 컷아웃·키보드만 피한다) */
                        val cut = insets.getInsets(WindowInsets.Type.displayCutout())
                        left = cut.left
                        top = cut.top
                        right = cut.right
                        bottom = if (ime.bottom > cut.bottom) ime.bottom else cut.bottom
                        /* v433 169: 상태바·내비바가 다시 보이면(visible) 잠깐 뒤 다시 숨김 (키보드가 떠 있는 동안은 건너뜀) */
                        val barVisible = insets.isVisible(WindowInsets.Type.statusBars()) || insets.isVisible(WindowInsets.Type.navigationBars())
                        if (ime.bottom <= 0 && barVisible) {
                            if (immersiveRehideAttempts < 10) immersiveRehideAttempts += 1
                            scheduleImmersiveRehide(200L + immersiveRehideAttempts * 150L)
                        } else if (ime.bottom <= 0) {
                            immersiveRehideAttempts = 0
                        }
                    } else {
                        val bars = insets.getInsets(
                            WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout()
                        )
                        left = bars.left
                        top = bars.top
                        right = bars.right
                        bottom = if (ime.bottom > bars.bottom) ime.bottom else bars.bottom
                    }
                } else {
                    // v194: Android 10 이하도 같은 방식으로 — systemWindowInset(예전 창 여백)으로 잰다
                    @Suppress("DEPRECATION")
                    run {
                        left = insets.systemWindowInsetLeft
                        top = insets.systemWindowInsetTop
                        right = insets.systemWindowInsetRight
                        bottom = insets.systemWindowInsetBottom
                    }
                    // v433 169: 구형 기기에서 바가 다시 보이면(inset > 0) 재숨김
                    if (immersiveNavOn && (top > 0 || bottom > 0)) scheduleImmersiveRehide(200L)
                }
                if (left < 0) left = 0
                if (top < 0) top = 0
                if (right < 0) right = 0
                if (bottom < 0) bottom = 0
                if (v.paddingLeft != left || v.paddingTop != top ||
                    v.paddingRight != right || v.paddingBottom != bottom
                ) {
                    v.setPadding(left, top, right, bottom)
                }
                /* v299: 페이지에도 html.jb-native-insets + --jb-nav-b(dp) 를 넣어 CSS 이중 가산을 끈다 */
                pushNativeInsetCss(left, top, right, bottom)
                insets
            }
            host.requestApplyInsets()
        } catch (t: Throwable) {
            Log.w(TAG, "edge-to-edge inset 실패: ${t.message}")
        }
    }

    /**
     * v185(Play targetSdk 36): Android 16 에서는 예측형 뒤로 가기가 기본이라 onBackPressed() 대신
     * OnBackInvokedCallback 으로 뒤로 가기를 받는다. Android 13+ 에서만 등록한다.
     */
    private var backCallbackRegistered = false
    private fun registerPredictiveBack() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) return
        try {
            onBackInvokedDispatcher.registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT,
                OnBackInvokedCallback { handleAppBack() }
            )
            backCallbackRegistered = true
        } catch (t: Throwable) {
            Log.w(TAG, "예측형 뒤로 가기 등록 실패: ${t.message}")
        }
    }

    /** 위쪽 여백(상태바·노치 높이)을 지금 위치에서 다시 재서 맞춘다. */
    private fun applyStatusBarInsetNow() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) return   // v185: WindowInsets 리스너가 처리
        try {
            val loc = IntArray(2)
            webView.getLocationInWindow(loc)
            if (loc[1] > 0) return              // 상태바 아래에서 시작 → 그대로 (여백 이미 있음)
            val resId = resources.getIdentifier("status_bar_height", "dimen", "android")
            var top = if (resId > 0) resources.getDimensionPixelSize(resId) else 0
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                val cut = window?.decorView?.rootWindowInsets?.displayCutout?.safeInsetTop ?: 0
                if (cut > top) top = cut
            }
            if (top <= 0) top = (24 * resources.displayMetrics.density).toInt()
            if (webView.paddingTop == top) return
            webView.setPadding(0, top, 0, 0)
            Log.i(TAG, "status bar inset ${top}px")
        } catch (t: Throwable) {
            Log.w(TAG, "status bar inset 실패: ${t.message}")
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // v435 ✈️ 공항 지오펜스 리시버 → WebView 브리지 전달 통로
        instance = this

        // v222 👆 이어폰 원터치 — EarphoneForegroundService 의 MediaSession 미디어 버튼을 이 Activity 로 넘긴다
        earphoneHostRef = java.lang.ref.WeakReference(this)
        // v318 🎧 이어폰 연결/해제를 즉시 감지 → audioRoute 이벤트 (자동모드 L/R 배지·패닝)
        registerAudioRouteCallback()

        // v188: 마지막으로 앱이 꺼진 이유를 filesDir/last_crash.txt 에 남긴다 (제보가 오면 바로 원인을 본다)
        installCrashLog()
        // v189: 동작 기록의 첫 줄 — 이 줄이 없으면 앱이 아예 새로 뜬 것이다 (프로세스가 통째로 죽었다는 뜻)
        jbTrace("onCreate v=" + appVersionLabel() + " saved=" + (savedInstanceState != null))
        // v372: 새 실행이면 true — WebView 리로드·액티비티/프로세스 복원(savedInstanceState != null)은 false → 방금 화면 유지
        v372FreshLaunch = (savedInstanceState == null)
        // v372: FCM 토큰 능동 조회 — onNewToken 에만 맡기지 않고 앱이 뜰 때마다 한 번 확인해 저장한다
        try {
            com.google.firebase.messaging.FirebaseMessaging.getInstance().token.addOnSuccessListener { tok ->
                if (!tok.isNullOrBlank()) {
                    BeeChatPush.saveToken(applicationContext, tok)
                    v372FcmToken = tok
                    ui.post { try { if (pageLoaded) deliverV372FcmToken() } catch (t: Throwable) { } }
                }
            }.addOnFailureListener { t -> Log.w(TAG, "v372 FCM 토큰 조회 실패: " + t.message) }
        } catch (t: Throwable) { Log.w(TAG, "v372 FCM 토큰 조회 예외: " + t.message) }

        // v179: 카메라 앱을 다녀오는 사이 Activity 가 다시 만들어져도 cameraOutputUri 를 잃지 않게 되살린다
        try {
            val savedUri = savedInstanceState?.getString("jb_camera_output_uri")
            if (!savedUri.isNullOrBlank()) cameraOutputUri = Uri.parse(savedUri)
            cameraOutputPath = savedInstanceState?.getString("jb_camera_output_path")
            pendingCameraChooser = savedInstanceState?.getBoolean("jb_camera_chooser_pending", false) ?: false
        } catch (t: Throwable) { }
        // v188: 프로세스가 통째로 죽어 onSaveInstanceState 를 못 받은 경우 — 카메라를 열기 전에 적어 둔 값으로 되살린다
        if (savedInstanceState == null) {
            try {
                val pUri = camPrefs.getString("uri", null)
                if (!pUri.isNullOrBlank()) cameraOutputUri = Uri.parse(pUri)
                if (cameraOutputPath.isNullOrBlank()) cameraOutputPath = camPrefs.getString("path", null)
                if (!pendingCameraChooser) pendingCameraChooser = camPrefs.getBoolean("chooser", false)
                if (cameraOutputUri != null) Log.i(TAG, "v188: 카메라 사진 URI 되살림 (기기 저장값)")
            } catch (t: Throwable) { }
        }

        // v165: 홈 화면 위젯에서 열렸으면 그쪽 수동 모드 마이크로 시작한다 (페이지가 뜨면 넘긴다)
        widgetMicFromIntent(intent)
        // v166: ✈️ 공항 · 비행기 버튼으로 열렸으면 공항 혼잡도 · 내 비행기 창을 연다
        widgetAirportFromIntent(intent)
        // v223: 🎓 유튜브 학습 — 유튜브·Clipdown 앱에서 공유로 열렸으면 링크를 받아 둔다 (v435 172번 예약 메일 우선 분기 포함)
        sharedUrlFromIntent(intent)
        // v435 ✈️ 170번 공항 알림을 눌러 열렸으면 공항 코드를 받아 둔다
        airportExitFromIntent(intent)
        // v280: 🆘 SOS 홈 화면 바로가기·딥링크 — 앱이 열리자마자 SOS 창을 띄운다
        sosShortcutFromIntent(intent)
        // v348: 🐝 BeeChat 홈 화면 바로가기·딥링크 (junebee://beechat)
        messengerShortcutFromIntent(intent)
        // v360: 🔔 항공권 가격 알림 탭 → 특가 목록·노선 상세 열기
        flightPriceAlertFromIntent(intent)

        // v194: WebView 를 바탕 틀(rootFrame)에 담는다 — 여백은 이 틀에 주고, WebView 는 틀 안쪽으로 줄어든다.
        //   (예전처럼 WebView 에 padding 을 주면 CSS position:fixed; height:100dvh 인 창들이 padding 을 무시해
        //    닫기 단추가 상태바·3버튼 내비게이션 바 밑에 깔렸다 — 준 제보 2026-12-18)
        webView = WebView(this)
        rootFrame = FrameLayout(this)
        try {
            rootFrame.setBackgroundColor(android.graphics.Color.parseColor("#F2ECE1"))
        } catch (e: Exception) {
            // 무시
        }
        rootFrame.clipToPadding = true
        rootFrame.addView(
            webView,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
        setContentView(
            rootFrame,
            FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )

        // v185(Play targetSdk 36): Android 15+ 엣지투엣지 강제 — 상태바·내비게이션 바·노치·키보드 자리를 피한다
        // v194: 여백은 webView 가 아니라 바탕 틀(rootFrame)에 준다
        applyEdgeToEdgeInsets()
        // v423 ① → v433 169: 상태바(시계·배터리) + 하단 내비게이션 바(3버튼) 몰입형 숨김 (스와이프하면 잠깐 나타남)
        applyImmersiveNavBar423()
        // v433 169: 바가 다시 보이면 재숨김 감시(구형) + 창이 붙은 뒤 200ms 에 한 번 더 요청
        installImmersiveWatchers()
        scheduleImmersiveRehide(200L)
        // v185(Play targetSdk 36): Android 16 부터 예측형 뒤로 가기가 기본 — 콜백으로 받는다
        registerPredictiveBack()

        val s = webView.settings
        s.javaScriptEnabled = true
        s.domStorageEnabled = true            // localStorage (최근 기록·언어 설정)
        s.databaseEnabled = true
        applyStatusBarInset()
        s.allowFileAccess = false
        s.allowContentAccess = false
        s.mediaPlaybackRequiresUserGesture = false
        s.cacheMode = WebSettings.LOAD_DEFAULT
        s.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
        s.userAgentString = s.userAgentString + " TranslatorVoiceApp/1.0"

        // 페이지의 navigator.geolocation 사용 (현지 국가 언어 자동 맞추기)
        try {
            @Suppress("DEPRECATION")
            s.setGeolocationEnabled(true)
        } catch (e: Exception) {
            Log.w(TAG, "geolocation 설정: ${e.message}")
        }

        // 다크 모드는 페이지의 🌙 버튼이 직접 칠한다 (WebView 자동 반전은 끊다)
        try {
            if (WebViewFeature.isFeatureSupported(WebViewFeature.ALGORITHMIC_DARKENING)) {
                WebSettingsCompat.setAlgorithmicDarkeningAllowed(s, false)
            }
        } catch (e: Exception) {
            Log.w(TAG, "dark mode: ${e.message}")
        }

        try {
            webView.setBackgroundColor(android.graphics.Color.parseColor("#F2ECE1"))
        } catch (e: Exception) {
            // 무시
        }

        // assets/index.html 을 https://appassets.androidplatform.net/assets/ 로 서빙
        // (file:// 대신 https 오리진이라 localStorage·fetch 가 정상 동작한다)
        assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(
                view: WebView?,
                request: WebResourceRequest?
            ): WebResourceResponse? {
                if (request == null) return null
                return assetLoader.shouldInterceptRequest(request.url)
            }

            override fun shouldOverrideUrlLoading(
                view: WebView?,
                request: WebResourceRequest?
            ): Boolean {
                val url = request?.url ?: return false
                if (url.host == APP_HOST) return false
                // 웹 페이지 안의 바깥 링크(구글 지도·메일·전화)는 기기 앱으로 넘긴다.
                // target="_blank" 링크도 여기로 와서 새 창이 안 열리고 멈추는 문제를 막는다.
                val scheme = (url.scheme ?: "").lowercase(Locale.ROOT)
                if (scheme != "http" && scheme != "https" && scheme != "mailto" &&
                    scheme != "tel" && scheme != "geo" && scheme != "intent"
                ) return false
                return openExternal(url)
            }

            // ---- v128: 다리 자동 복구를 위한 페이지 로드 상태 ----
            override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                pageLoaded = false
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                pageLoaded = true
                Log.i(TAG, "페이지 로드 완료: ${url}")
                // v299: 페이지가 새로 뜨면 html.jb-native-insets · --jb-nav-b 를 다시 넣는다 (하단 여백 균일화)
                ui.postDelayed({ pushInsetCssFromHost() }, 120)
                // 로드가 끝난 뒤 다리가 정말 붙었는지 한 번 본다 (안 붙었으면 다시 붙인다)
                ui.postDelayed({ verifyBridge("page_finished") }, 700)
                // v165: 위젯에서 넘어온 수동 모드 마이크 요청을 페이지에 전한다
                ui.postDelayed({ deliverWidgetMic() }, 600)
                // v166: 위젯에서 넘어온 ✈️ 공항 · 비행기 요청도 곹 전한다
                ui.postDelayed({ deliverWidgetAirport() }, 650)
                // v185: 미니 팝업의 📸 카메라 번역 요청
                ui.postDelayed({ deliverWidgetCamera() }, 650)
                // v205: 위젯 하단 3버튼(메뉴주문 · 택시 · 출국심사) 요청
                ui.postDelayed({ deliverWidgetPageAction() }, 650)
                // v223: 공유 인텐트로 받은 🎓 유튜브 링크
                ui.postDelayed({ deliverSharedUrl() }, 650)
                // v280: 🆘 SOS 홈 화면 바로가기·딥링크
                ui.postDelayed({ deliverSosShortcut() }, 600)
                // v372: 페이지 로드 모드(콜드 스타트 true / 복원 false) 전달 — 바로가기 딥링크보다 먼저
                ui.postDelayed({ deliverV372PageLoad() }, 80)
                // v348 🐝 BeeChat 바로가기·알림 딥링크
                if (pendingMessengerShortcut) deliverMessengerShortcut()
                // v372: 능동 조회해 둔 FCM 토큰을 페이지에 알린다
                ui.postDelayed({ deliverV372FcmToken() }, 900)
                // v360 🔔 항공권 가격 알림 탭 → 특가 목록·노선 상세
                if (pendingOpenFlights) ui.postDelayed({ deliverOpenFlights() }, 650)
                // v279: 공유 인텐트로 받은 주소 → 🛡️ 판독 모달
                ui.postDelayed({ deliverSharedInspect() }, 650)
                // v435 170번 공항 이탈 → window.jbAirportTaxi.onAirportExit · 172번 공유 예약 메일 → window.jbSharedMail.onReceive
                if (pendingAirportExit.isNotEmpty()) ui.postDelayed({ deliverAirportExit() }, 650)
                if (pendingSharedMail.isNotEmpty()) ui.postDelayed({ deliverSharedMail() }, 650)
                // v357: 플로팅 기본 꺼짐 — 앱을 열자마자 권한 안내를 띄우지 않는다(헤더 🐝 PRO·설정 버튼을 눌렀을 때만)
            }

            /**
             * v128: 백그라운드에서 렌더러 프로세스가 죽으면(메모리 부족·크래시) 이 WebView 는 더 쓸 수 없다.
             * 그대로 두면 화면만 남고 다리(AndroidBridge)가 사라져 무료(웹) 버전처럼 보인다 → 화면을 다시 만든다.
             */
            override fun onRenderProcessGone(view: WebView?, detail: RenderProcessGoneDetail?): Boolean {
                val crashed = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) detail?.didCrash() else null
                val prio = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) detail?.rendererPriorityAtExit() ?: -1 else -1
                Log.w(TAG, "렌더러 프로세스 종료 (crash=$crashed) — 화면을 다시 만든다")
                // v189: 이 순간을 last_crash.txt + 동작 기록에 남긴다 (🐛 버튼으로 사용자가 그대로 보낼 수 있다)
                jbTrace("renderer-gone didCrash=" + crashed + " prio=" + prio)
                try { writeRendererCrashLog(crashed, prio) } catch (t: Throwable) { }
                pageLoaded = false
                bridgeRepairs = 0                    // 새 화면이니 다시 붙여 볼 수 있다
                try {
                    (view?.parent as? ViewGroup)?.removeView(view)
                } catch (e: Exception) {
                    // 이미 빠져 있음
                }
                try {
                    view?.destroy()
                } catch (e: Exception) {
                    // 무시
                }
                // v189: 카메라 앱이 앞에 있는 동안(앱이 화면 앞에 없을 때) recreate() 를 하면
                //   액티비티가 사라진 채로 남아 사용자에게는 "앱이 꺼진 것"으로 보였다.
                //   → 화면 앞에 없으면 표시만 해 두고, onResume 에서 다시 만든다.
                if (isFinishing || (Build.VERSION.SDK_INT >= 17 && isDestroyed)) return true
                if (!pageResumed) {
                    rendererDeadPending = true
                    Log.i(TAG, "v189: 앱이 앞에 없음 — 돌아오면 화면을 다시 만든다")
                    return true
                }
                ui.postDelayed({
                    try {
                        recreate()
                    } catch (e: Exception) {
                        Log.w(TAG, "recreate 실패: ${e.message}")
                    }
                }, 150L)
                return true                          // true 를 돌려줘야 앱이 죽지 않는다
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(m: ConsoleMessage): Boolean {
                Log.d(TAG, "console: ${m.message()} @${m.lineNumber()}")
                return true
            }

            /**
             * 페이지의 getUserMedia(라이브 카메라) 요청.
             * WebView 는 스스로 허용하지 않는다. 앱이 매니페스트 권한과 실행 중 권한을
             * 확인해서 grant / deny 해 줘야 카메라 화면이 열린다.
             */
            override fun onPermissionRequest(request: PermissionRequest?) {
                if (request == null) return
                if (request.origin?.host != APP_HOST) {
                    request.deny()
                    return
                }
                val wanted = request.resources
                if (wanted == null || wanted.isEmpty()) {
                    request.deny()
                    return
                }
                val grantable = ArrayList<String>(wanted.size)
                val missing = LinkedHashSet<String>()
                for (r in wanted) {
                    when (r) {
                        PermissionRequest.RESOURCE_VIDEO_CAPTURE -> {
                            grantable.add(r)
                            if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                                missing.add(Manifest.permission.CAMERA)
                            }
                        }
                        PermissionRequest.RESOURCE_AUDIO_CAPTURE -> {
                            grantable.add(r)
                            if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                                missing.add(Manifest.permission.RECORD_AUDIO)
                            }
                        }
                        else -> {
                            // 화면 공유 같은 나머지 자원은 쓰지 않는다
                        }
                    }
                }
                if (grantable.isEmpty()) {
                    request.deny()
                    return
                }
                if (missing.isEmpty()) {
                    try {
                        request.grant(grantable.toTypedArray())
                    } catch (e: Exception) {
                        Log.w(TAG, "카메라/마이크 허용 실패: ${e.message}")
                        try {
                            request.deny()
                        } catch (ignored: Exception) {
                            // 이미 취소된 요청
                        }
                    }
                    return
                }
                // 실행 중 권한부터 물어보고, 결과는 onRequestPermissionsResult 에서 처리한다
                try {
                    pendingMediaRequest?.deny()
                } catch (e: Exception) {
                    // 이전 요청이 이미 취소됨
                }
                pendingMediaRequest = request
                try {
                    requestPermissions(missing.toTypedArray(), REQ_MEDIA)
                } catch (e: Exception) {
                    Log.w(TAG, "카메라/마이크 권한 요청 실패: ${e.message}")
                    pendingMediaRequest = null
                    request.deny()
                }
            }

            override fun onPermissionRequestCanceled(request: PermissionRequest?) {
                if (request != null && pendingMediaRequest === request) {
                    pendingMediaRequest = null
                }
            }

            /**
             * 페이지의 navigator.geolocation 요청.
             * WebView 는 스스로 허용하지 않으므로 앱이 허용해 줘야 GPS 로 현지 국가 언어를 맞출 수 있다.
             * 위치 권한이 아직 없으면 실행 중 권한을 물어보고, 답이 오면 그때 허용/거절을 알려 준다.
             */
            override fun onGeolocationPermissionsShowPrompt(
                origin: String?,
                callback: GeolocationPermissions.Callback?
            ) {
                if (callback == null) return
                val host = try {
                    Uri.parse(origin ?: "").host
                } catch (e: Exception) {
                    null
                }
                if (host != APP_HOST) {
                    callback.invoke(origin, false, false)
                    return
                }
                if (hasLocation()) {
                    locDenied = false; locAsked = false; locRequestInFlight = false
                    callback.invoke(origin, true, false)
                    return
                }
                if (locDenied && !locRequestInFlight) {
                    callback.invoke(origin, false, false)
                    return
                }
                pendingGeoRequest?.invoke(pendingGeoOrigin, false, false)
                pendingGeoRequest = callback
                pendingGeoOrigin = origin
                /* v387: 이미 물어봤는데 실제 요청이 진행 중이 아니면(중단·유실) 다시 묻는다 — pending 이 영원히 안 끝나는 것 방지 */
                if (locRequestInFlight) return
                locAsked = false
                askLocationIfNeeded()
                if (!locRequestInFlight) {
                    /* 권한 요청을 못 걸었으면(예외 등) 기다리지 않고 거절로 응답한다 */
                    pendingGeoRequest = null
                    pendingGeoOrigin = null
                    callback.invoke(origin, false, false)
                }
            }

            override fun onGeolocationPermissionsHidePrompt() {
                pendingGeoRequest = null
                pendingGeoOrigin = null
            }

            /** 📷 카메라 번역 · 🖼️ 사진 버튼(<input type="file">)이 실제로 열리도록.
             *  v306: 메뉴주문 📷/🖼️ · 영수증 · 앨범 번역 등 모든 파일 버튼 공통 경로를 try/catch 로 감싸고,
             *  예외가 나도 filePathCallback 을 반드시 onReceiveValue(null) 로 비워 WebView 가 이후
             *  onShowFileChooser 를 영구 무시하지 않게 한다. (v306: 다중 선택은 startPhotoPicker(multiple) 로 전달) */
            override fun onShowFileChooser(
                view: WebView?,
                callback: ValueCallback<Array<Uri>>?,
                params: FileChooserParams?
            ): Boolean {
                return try {
                    finishFileChooser(null)     // 이전 요청이 남아 있으면 먼저 비운다
                    if (callback == null) return false
                    filePathCallback = callback
                    val accepts = params?.acceptTypes?.joinToString(",") ?: ""
                    jbTrace("파일선택 요청 capture=" + (params?.isCaptureEnabled == true) +
                            " accept=" + accepts + " mode=" + (params?.mode ?: -1))
                    // v226 🎵 내 음악 플레이어 — <input type="file" accept="audio…" multiple> (audio MIME 전체)
                    //   예전에는 무조건 사진 선택기(image/*)만 열어서 음악 파일을 고를 수 없었다
                    if (accepts.contains("audio", ignoreCase = true)) {
                        jbTrace("음악 선택기 열기")
                        if (startAudioPicker(multiple = true)) return true
                        finishFileChooser(null)
                        return false
                    }
                    // v388 64번 🎞 「짧은 영상 · GIF 올리기」 — accept="image/gif,video/mp4" 는 문서 선택기로 GIF·MP4 만 (다중 선택)
                    if (accepts.contains("video", ignoreCase = true)) {
                        jbTrace("영상·GIF 선택기 열기")
                        if (startMediaPicker()) return true
                        finishFileChooser(null)
                        return false
                    }
                    if (params?.isCaptureEnabled != true) {
                        val v306multi = params?.mode == WebChromeClient.FileChooserParams.MODE_OPEN_MULTIPLE
                        jbTrace("앨범(문서 선택기) 열기 multiple=" + v306multi)
                        val ok = try { startPhotoPicker(v306multi) } catch (e: Throwable) { Log.w(TAG, "사진 선택기 실패: ${e.message}"); false }
                        if (!ok) finishFileChooser(null)
                        return ok
                    }
                    // v140: 카메라 권한이 없으면 카메라 앱을 부르기 전에 먼저 물어본다.
                    //   예전에는 권한 확인 없이 startCameraCapture() 를 불러 SecurityException 으로 앱이 꺼졌다.
                    //   권한을 묻는 동안에도 WebView 는 우리 답을 기다리므로 여기서는 반드시 true 로 답하고
                    //   (finishFileChooser(null) 을 부르면 콜백이 사라져 사진첩이 멈춘다), 답이 오면
                    //   onRequestPermissionsResult(REQ_CAMERA_PICK) 에서 카메라를 이어서 연다.
                    if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                        pendingCameraChooser = true
                        try {
                            requestPermissions(arrayOf(Manifest.permission.CAMERA), REQ_CAMERA_PICK)
                        } catch (e: Exception) {
                            Log.w(TAG, "카메라 권한 요청 실패: ${e.message}")
                            pendingCameraChooser = false
                            if (!startCameraCapture()) { finishFileChooser(null); return false }   // 물어보지 못하면 그대로 열어 본다
                        }
                        return true
                    }
                    if (!startCameraCapture()) { finishFileChooser(null); return false }
                    true                             // 이미 콜백을 넘겨받았으므로 WebView 에 false 를 주지 않는다
                } catch (t: Throwable) {
                    Log.w(TAG, "v306 onShowFileChooser 오류 → 콜백 비움: ${t.message}")
                    try { finishFileChooser(null) } catch (t2: Throwable) { }
                    false
                }
            }
        }

        webView.addJavascriptInterface(JsBridge(), "AndroidBridge")

        // v348 🐝 BeeChat 알림 채널 3종(소리·진동·무음) — 앱을 열 때 한 번 만들어 둔다
        try { BeeChatNotifications.ensureChannels(this) } catch (t: Throwable) { Log.w(TAG, "BeeChat 채널 생성 실패: ${t.message}") }

        // whisper.cpp 모델(57MB)을 백그라운드에서 미리 열어 둔다 — 첫 인식이 빨라진다
        speech = WhisperSpeech(this)
        Thread({ WhisperEngine.preload(applicationContext) }, "whisper-warmup").start()

        initTts()
        askMicIfNeeded()
        // v435 ✈️ 공항 지오펜스 — 이미 위치 권한이 있고 토글이 켜져 있을 때만 조용히 다시 등록한다 (권한 창 없음)
        try { airportGeofenceBoot() } catch (t: Throwable) { Log.w(TAG, "v435 geofence boot: ${t.message}") }

        /* v250 🎧 블루투스 상태 리시버 — onCreate 에서 등록하고 onDestroy 에서 해제한다.
           예전에는 onResume/onPause 에서 등록·해제해, 이어폰 모드로 화면이 꺼진(onPause) 동안
           블루투스를 껐다 켜면 아무 일도 일어나지 않았다 (SCO 라우팅·통화 오인 상태가 그대로 남음) */
        registerBtReceiver()

        // 페이지는 TTS 가 준비된 뒤에 띄운다 (페이지가 canSpeak 을 한 번만 판단하기 때문)
        // 1.5초 안에 준비되지 않으면 그냥 띄운다.
        loadPageWhenReady()
    }

    private fun loadPageWhenReady() {
        val startedAt = System.currentTimeMillis()
        fun tick() {
            if (ttsReady || System.currentTimeMillis() - startedAt > 1500) {
                // v280: SOS 바로가기로 열렸으면 ?sos=1 을 붙여 페이지에서도 바로 SOS 창을 연다
                webView.loadUrl(if (pendingSosShortcut) PAGE_URL + "?sos=1" else PAGE_URL)
                return
            }
            ui.postDelayed({ tick() }, 100)
        }
        tick()
    }

    // =====================================================================
    //  v165: 🐝 홈 화면 위젯 — "앱을 열자마자 그쪽 수동 모드 마이크"
    // =====================================================================

    /** 위젯이 넘긴 EXTRA_WIDGET_MIC("left"|"right")을 적어 두고, 페이지가 준비됐으면 바로 넘긴다 */
    private fun widgetMicFromIntent(intent: Intent?) {
        if (intent == null) return
        val side = try { intent.getStringExtra(QuickTranslateWidget.EXTRA_WIDGET_MIC) } catch (e: Exception) { null }
        if (side != "left" && side != "right") return
        pendingWidgetMic = side
        try {
            intent.removeExtra(QuickTranslateWidget.EXTRA_WIDGET_MIC)      // 같은 Intent 로 또 켜지지 않게
        } catch (e: Exception) {
            // 무시
        }
        Log.i(TAG, "위젯 빠른 번역 요청: $side (pageLoaded=$pageLoaded)")
        if (pageLoaded) deliverWidgetMic()
    }

    /** 페이지 부팅 뒤 window.jbWidgetStartMic(side) 를 부른다 (없으면 조금 뒤 한 번 더) */
    private fun deliverWidgetMic() {
        val side = pendingWidgetMic
        if (side.isEmpty()) return
        pendingWidgetMic = ""
        val token = ++widgetMicSent
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jbWidgetStartMic === 'function'){ window.jbWidgetStartMic('$side'); return 'ok'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != widgetMicSent) return@evaluateJavascript
                Log.i(TAG, "위젯 빠른 번역 전달($side): $r")
                if (r != null && r.contains("no") && pendingWidgetMic.isEmpty()) {
                    // 페이지 쪽 함수가 아직 없다 — 조금 뒤 한 번 더 (부트가 늦는 기기)
                    pendingWidgetMic = side
                    ui.postDelayed({ deliverWidgetMic() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "위젯 빠른 번역 전달 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v178: 폰 뒤로 가기 — 열린 페이지·모달·서랍을 먼저 닫는다
    // =====================================================================
    /* v178 이전에는 뒤로 가기를 누르면 WebView 기록이 없어 곧바로 앱 밖으로 나갔다
       (여행비서·설정·사진 번역 창이 열려 있어도 앱이 꺼졌다).
       이제는 페이지의 window.jbHandleBack() 을 먼저 부른다 —
         · 열린 창이 있으면 그 창만 닫고 true 를 돌려준다 (앱은 그대로)
         · 메인 화면이면 false — 이때만 '뒤로 한 번 더 누르면 종료' 확인 뒤 앱을 끝낸다 */
    private var lastBackAt = 0L

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        // Android 13+ 는 예측형 뒤로 가기 콜백(registerPredictiveBack)이 먼저 받는다 — 이중 호출 방지
        if (backCallbackRegistered) return
        handleAppBack()
    }

    /** 뒤로 가기 한 번 처리 — 페이지의 window.jbHandleBack() 이 열린 창을 닫고, 메인 화면이면 종료 확인 (v178·v185) */
    private fun handleAppBack() {
        var answered = false
        try {
            webView.evaluateJavascript(
                "(function(){try{return (window.jbHandleBack&&window.jbHandleBack())?'1':'0';}catch(e){return '0';}})()"
            ) { r ->
                answered = true
                val handled = r != null && r.contains("1")
                if (!handled) exitAfterBackConfirm()
            }
        } catch (t: Throwable) {
            Log.w(TAG, "뒤로 가기 확인 실패: ${t.message}")
        }
        if (!answered) {
            // 페이지가 없거나 다리가 끊긴 경우 — 조금 기다렸다가 그래도 답이 없으면 기본 동작
            ui.postDelayed({
                if (!answered) exitAfterBackConfirm()
            }, 600)
        }
    }

    /** 메인 화면에서 뒤로 가기 — 2초 안에 한 번 더 누르면 앱을 끝낸다 (v178) */
    private fun exitAfterBackConfirm() {
        val now = SystemClock.uptimeMillis()
        if (now - lastBackAt in 1L..2000L) {
            lastBackAt = 0L
            finish()
            return
        }
        lastBackAt = now
        try {
            Toast.makeText(this, "뒤로 한 번 더 누르면 종료해요", Toast.LENGTH_SHORT).show()
        } catch (e: Exception) {
            // 무시
        }
    }

    /** 앱이 이미 떠 있는 상태에서 위젯을 누르면 여기로 들어온다 (singleTop) */
    /** v179: 화면 상태 저장 — 카메라가 찍은 원본 URI·경로를 재생성 때도 잃지 않게 */
    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        // v179: 카메라 찍는 동안 Activity 가 재생성돼도 찍은 사진의 URI 를 잃지 않게 저장한다
        try {
            val u = cameraOutputUri
            if (u != null) outState.putString("jb_camera_output_uri", u.toString())
            val p = cameraOutputPath
            if (!p.isNullOrBlank()) outState.putString("jb_camera_output_path", p)
            outState.putBoolean("jb_camera_chooser_pending", pendingCameraChooser)
        } catch (t: Throwable) { }
    }

    // =====================================================================
    //  v188 🩺 마지막 크래시 기록 — "사진 찍고 나면 앱이 꺼져요" 같은 제보의 원인을 바로 본다
    //    · 처리되지 않은 예외를 filesDir/last_crash.txt 에 남기고, 원래 처리기(앱 종료)로 그대로 넘긴다
    //    · 앱 화면·동작은 건드리지 않는다 (남기는 것만 한다)
    // =====================================================================
    private fun installCrashLog() {
        try {
            val prev = Thread.getDefaultUncaughtExceptionHandler()
            if (prev is CrashLogHandler) return          // 두 번 설치하지 않는다
            Thread.setDefaultUncaughtExceptionHandler(CrashLogHandler(prev))
        } catch (t: Throwable) { }
    }

    private inner class CrashLogHandler(private val prev: Thread.UncaughtExceptionHandler?) :
        Thread.UncaughtExceptionHandler {
        override fun uncaughtException(th: Thread, ex: Throwable) {
            try { writeCrashLog(th, ex) } catch (t: Throwable) { }
            prev?.uncaughtException(th, ex)             // 원래대로 앱을 끝낸다 (여기서 멈추면 화면이 얼어붙는다)
        }
    }

    /** 파일 두 개만 쓴다 (last_crash.txt · 그 전 것 last_crash_prev.txt) — 저장 공간을 잡아먹지 않게 */
    private fun writeCrashLog(th: Thread, ex: Throwable) {
        try {
            val f = File(filesDir, "last_crash.txt")
            if (f.exists()) {
                try { f.renameTo(File(filesDir, "last_crash_prev.txt")) } catch (t: Throwable) { }
            }
            val sw = java.io.StringWriter()
            ex.printStackTrace(java.io.PrintWriter(sw))
            var body = sw.toString()
            if (body.length > 20000) body = body.substring(0, 20000)
            val when0 = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.US)
                .format(java.util.Date())
            val head = "when=" + when0 + "\nthread=" + th.name + "\nversion=" + appVersionLabel() +
                "\nmodel=" + Build.MANUFACTURER + " " + Build.MODEL + " / Android " +
                Build.VERSION.RELEASE + " (API " + Build.VERSION.SDK_INT + ")\n\n"
            f.writeText(head + body)
        } catch (t: Throwable) { }
    }

    private fun appVersionLabel(): String = try {
        val pi = packageManager.getPackageInfo(packageName, 0)
        @Suppress("DEPRECATION")
        val code = if (Build.VERSION.SDK_INT >= 28) pi.longVersionCode else pi.versionCode.toLong()
        (pi.versionName ?: "") + " (" + code + ")"
    } catch (t: Throwable) { "" }

    // =====================================================================
    //  v189 🩺 최근 동작 기록 — "어디까지 하다가 꺼졌는지"를 남긴다
    //    · 페이지도 AndroidBridge.trace('menu:run') 처럼 같은 자리에 한 줄씩 남긴다
    //    · 앱이 통째로 죽어도 남도록 파일에도 쓴다 (250ms 에 한 번만, 80줄까지만)
    // =====================================================================
    private fun jbTrace(tag: String) {
        try {
            val line = java.text.SimpleDateFormat("HH:mm:ss.SSS", java.util.Locale.US)
                .format(java.util.Date()) + " " + tag.replace('\n', ' ')
            synchronized(traceLock) {
                traceLines.addLast(line)
                while (traceLines.size > 80) traceLines.removeFirst()
            }
            val now = SystemClock.uptimeMillis()
            if (now - traceFlushedAt < 250L) return
            traceFlushedAt = now
            flushTrace()
        } catch (t: Throwable) { }
    }

    private fun traceText(): String = try {
        synchronized(traceLock) { traceLines.joinToString("\n") }
    } catch (t: Throwable) { "" }

    private fun flushTrace() {
        try {
            if (traceLines.isEmpty()) return
            File(filesDir, "jb_trace.txt").writeText(traceText())
        } catch (t: Throwable) { }
    }

    /** 화면 엔진(렌더러)이 죽었을 때 — last_crash.txt 에 이유와 그 직전 동작을 남긴다 */
    private fun writeRendererCrashLog(didCrash: Boolean?, priority: Int) {
        try {
            val f = File(filesDir, "last_crash.txt")
            if (f.exists()) {
                try { f.renameTo(File(filesDir, "last_crash_prev.txt")) } catch (t: Throwable) { }
            }
            val when0 = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.US)
                .format(java.util.Date())
            val head = "when=" + when0 + "\nkind=renderer_gone\nthread=ui\nversion=" + appVersionLabel() +
                "\nmodel=" + Build.MANUFACTURER + " " + Build.MODEL + " / Android " +
                Build.VERSION.RELEASE + " (API " + Build.VERSION.SDK_INT + ")" +
                "\ndidCrash=" + (didCrash ?: "?") + "\nrendererPriorityAtExit=" + priority +
                "\npageLoaded=" + pageLoaded + "\nresumed=" + pageResumed +
                "\nttsBusy=" + ttsBusy + "\nsrActive=" + srActive + "\n\n"
            f.writeText(head + "--- 최근 동작 ---\n" + traceText())
            flushTrace()
        } catch (t: Throwable) { }
    }

    /**
     * 🐛 최근 오류 로그 복사 — last_crash.txt(그 전 것) + 최근 동작 기록.
     *
     * v190: 앱이 **꺼지지 않았는데 아무 일도 안 일어나는** 증상(예: "메뉴판 사진 확인을 눌러도 그대로")은
     *  last_crash.txt 가 없어서 지금까지는 "저장된 오류 없음" 만 나왔다 — 그런데 그때 필요한 것은
     *  오류가 아니라 **어디까지 했는지**다. 그래서 오류 파일이 없어도 jb_trace.txt(동작 기록)가 있으면
     *  반드시 돌려준다. 아무 기록도 없을 때만 "" (화면은 '저장된 오류 없음').
     */
    private fun crashBundleText(): String {
        try {
            val f = File(filesDir, "last_crash.txt")
            val p = File(filesDir, "last_crash_prev.txt")
            val hasCrash = f.exists() || p.exists()
            // 동작 기록: 이번에 켜진 뒤의 메모리 기록이 우선, 없으면 지난번 실행이 남긴 파일(jb_trace.txt)
            var tr = traceText()
            if (tr.isBlank()) {
                tr = try {
                    val tf = File(filesDir, "jb_trace.txt")
                    if (tf.exists()) tf.readText() else ""
                } catch (t: Throwable) { "" }
            }
            if (!hasCrash && tr.isBlank()) return ""
            val sb = StringBuilder()
            sb.append("June bee ").append(appVersionLabel()).append("\n")
            sb.append("model=").append(Build.MANUFACTURER).append(' ').append(Build.MODEL)
                .append(" / Android ").append(Build.VERSION.RELEASE)
                .append(" (API ").append(Build.VERSION.SDK_INT).append(")\n")
            sb.append("cameraFallbackSeq=").append(camFallbackSeq)
                .append(" pageLoaded=").append(pageLoaded)
                .append(" traceLines=").append(traceLines.size).append("\n")
            if (!hasCrash) sb.append("\n(앱이 꺼진 기록은 없습니다 — 동작 기록만 있습니다)\n")
            if (f.exists()) {
                sb.append("\n=== 최근 오류 ===\n")
                var t = try { f.readText() } catch (e: Throwable) { "" }
                if (t.length > 12000) t = t.substring(0, 12000)
                sb.append(t).append("\n")
            }
            if (p.exists()) {
                sb.append("\n=== 그 전 오류 ===\n")
                var t = try { p.readText() } catch (e: Throwable) { "" }
                if (t.length > 6000) t = t.substring(0, 6000)
                sb.append(t).append("\n")
            }
            if (tr.isNotBlank()) {
                if (tr.length > 12000) tr = tr.substring(tr.length - 12000)
                sb.append("\n=== 지금까지 동작 ===\n").append(tr).append("\n")
            }
            return sb.toString()
        } catch (t: Throwable) { return "" }
    }

    override fun onNewIntent(intent: Intent?) {
        super.onNewIntent(intent)
        try { if (intent != null) setIntent(intent) } catch (e: Exception) { }
        widgetMicFromIntent(intent)
        widgetAirportFromIntent(intent)
        sharedUrlFromIntent(intent)
        airportExitFromIntent(intent)            // v435 ✈️ 공항 알림 탭
        sosShortcutFromIntent(intent)
        messengerShortcutFromIntent(intent)      // v348 🐝 BeeChat 바로가기
        flightPriceAlertFromIntent(intent)       // v360 🔔 항공권 가격 알림 탭
    }

    // =====================================================================
    //  v166: ✈️ 위젯 '공항 · 비행기' — "공항 혼잡도 · 내 비행기 창을 바로"
    // =====================================================================

    /** 위젯이 넘긴 EXTRA_WIDGET_ACTION("airport")을 적어 두고, 페이지가 준비됐으면 바로 넘긴다 */
    private fun widgetAirportFromIntent(intent: Intent?) {
        if (intent == null) return
        val act = try { intent.getStringExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION) } catch (e: Exception) { null }
        // v185: 📸 카메라 번역 요청은 따로 처리한다
        if (act == QuickTranslateWidget.WIDGET_ACTION_CAMERA) {
            pendingWidgetCamera = true
            try { intent.removeExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION) } catch (e: Exception) { }
            Log.i(TAG, "위젯 카메라 번역 요청 (pageLoaded=$pageLoaded)")
            if (pageLoaded) deliverWidgetCamera()
            return
        }
        // v205: 위젯 하단 3버튼 — 🍽️ 메뉴주문 · 🪪 출국심사
        // v215: 🚕 택시 → 🆘 SOS (여권 정보 비상 연락처·위치·문구로 긴급 문자 발송)
        // v355: 🚨 가족 SOS 위젯 — 번호가 비었을 때 탭하면 앱 설정의 가족 SOS 위젯 칸을 연다("soswidget")
        if (act == QuickTranslateWidget.WIDGET_ACTION_MENU ||
            act == QuickTranslateWidget.WIDGET_ACTION_SOS ||
            act == QuickTranslateWidget.WIDGET_ACTION_EXAM ||
            act == SosWidgetProvider.WIDGET_ACTION_SOS_SETTINGS
        ) {
            pendingWidgetPageAction = act
            try { intent.removeExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION) } catch (e: Exception) { }
            Log.i(TAG, "위젯 $act 요청 (pageLoaded=$pageLoaded)")
            if (pageLoaded) deliverWidgetPageAction()
            return
        }
        if (act != QuickTranslateWidget.WIDGET_ACTION_AIRPORT) return
        pendingWidgetAirport = true
        try {
            intent.removeExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION)   // 같은 Intent 로 또 열리지 않게
        } catch (e: Exception) {
            // 무시
        }
        Log.i(TAG, "위젯 공항·비행기 요청 (pageLoaded=$pageLoaded)")
        if (pageLoaded) deliverWidgetAirport()
    }

    /** v185: 페이지 부팅 뒤 window.jbWidgetAction('camera') 를 불러 📸 카메라 번역을 바로 연다 */
    private fun deliverWidgetCamera() {
        if (!pendingWidgetCamera) return
        pendingWidgetCamera = false
        val token = ++widgetCameraSent
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jbWidgetAction === 'function'){ window.jbWidgetAction('camera'); return 'ok'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != widgetCameraSent) return@evaluateJavascript
                Log.i(TAG, "위젯 카메라 번역 전달: $r")
                if (r != null && r.contains("no") && !pendingWidgetCamera) {
                    pendingWidgetCamera = true
                    ui.postDelayed({ deliverWidgetCamera() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "위젯 카메라 번역 전달 실패: ${t.message}")
        }
    }

    /** v205/v215: 위젯 하단 3버튼(menu/sos/exam) — 페이지 부팅 뒤 window.jbWidgetAction(action) 을 부른다 */
    private fun deliverWidgetPageAction() {
        val act = pendingWidgetPageAction
        if (act.isNullOrBlank()) return
        pendingWidgetPageAction = ""
        val token = ++widgetPageActionSent
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jbWidgetAction === 'function'){ return window.jbWidgetAction('$act'); } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != widgetPageActionSent) return@evaluateJavascript
                Log.i(TAG, "위젯 $act 전달: $r")
                if (r != null && r.contains("no") && pendingWidgetPageAction.isBlank()) {
                    pendingWidgetPageAction = act
                    ui.postDelayed({ deliverWidgetPageAction() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "위젯 $act 전달 실패: ${t.message}")
        }
    }

    /** 페이지 부팅 뒤 window.jbWidgetOpenAirport() 를 부른다 (없으면 조금 뒤 한 번 더) */
    private fun deliverWidgetAirport() {
        if (!pendingWidgetAirport) return
        pendingWidgetAirport = false
        val token = ++widgetAirportSent
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jbWidgetOpenAirport === 'function'){ window.jbWidgetOpenAirport(); return 'ok'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != widgetAirportSent) return@evaluateJavascript
                Log.i(TAG, "위젯 공항·비행기 전달: $r")
                if (r != null && r.contains("no") && !pendingWidgetAirport) {
                    // 페이지 쪽 함수가 아직 없다 — 조금 뒤 한 번 더 (부트가 늦는 기기)
                    pendingWidgetAirport = true
                    ui.postDelayed({ deliverWidgetAirport() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "위젯 공항·비행기 전달 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v223 🎓 유튜브 학습 — 유튜브·Clipdown 앱에서 "공유 → June bee"
    //    · ACTION_SEND(text/plain) 의 EXTRA_TEXT 에서 유튜브 링크를 찾아 두고
    //    · 페이지가 준비되면 window.jb223OnSharedUrl(url) → 「이 영상을 학습할까요?」 확인 팝업
    // =====================================================================

    /** 공유 인텐트(ACTION_SEND)의 EXTRA_TEXT 에서 유튜브 링크를 찾아 두고, 페이지가 준비됐으면 바로 넘긴다 */
    private fun sharedUrlFromIntent(intent: Intent?) {
        if (intent == null) return
        try {
            if (intent.action != Intent.ACTION_SEND) return
            val text = intent.getStringExtra(Intent.EXTRA_TEXT) ?: return
            // v435 172번: 메일 앱 [공유] → 예약 컨펌 메일이면 v279 URL 판독 모달보다 먼저 예약 확인서 파싱 경로로 보낸다
            //   (메일 본문에 http(s) 링크가 들어 있어도 URL 판독으로 빼앗기지 않는다)
            val subj = try { intent.getStringExtra(Intent.EXTRA_SUBJECT) ?: "" } catch (eS: Exception) { "" }
            val mailText = if (subj.isNotBlank() && !text.contains(subj)) (subj + "\n" + text) else text
            if (isBookingConfirmationMail(mailText)) {
                val body = if (mailText.length > 24000) mailText.substring(0, 24000) else mailText
                pendingSharedMail = body
                queuedSharedMail = body
                sharedMailTries = 0
                try { intent.removeExtra(Intent.EXTRA_TEXT); intent.removeExtra(Intent.EXTRA_SUBJECT) } catch (e: Exception) { }
                Log.i(TAG, "v435 공유 예약 메일 수신 len=" + body.length + " (pageLoaded=$pageLoaded)")
                if (pageLoaded) deliverSharedMail()
                return
            }
            // v279: 🛡️ 공유한 글 안에 http(s) 주소가 있으면 유튜브 여부와 상관없이 먼저 주소 판독 모달로 보낸다
            val anyUrl = extractAnyUrl(text)
            if (anyUrl.isNotBlank()) {
                pendingSharedInspect = anyUrl
                try { intent.removeExtra(Intent.EXTRA_TEXT) } catch (e: Exception) { }
                Log.i(TAG, "v279 공유 주소 수신: $anyUrl (pageLoaded=$pageLoaded)")
                if (pageLoaded) deliverSharedInspect()
                return
            }
            if (!JB_YT_STUDY_ENABLED) return   // v264: 유튜브 학습 숨김 중에는 공유 인텐트를 조용히 무시
            val url = extractYoutubeUrl(text)
            if (url.isBlank()) return
            pendingSharedUrl = url
            try { intent.removeExtra(Intent.EXTRA_TEXT) } catch (e: Exception) { }
            Log.i(TAG, "v223 공유 링크 수신: $url (pageLoaded=$pageLoaded)")
            if (pageLoaded) deliverSharedUrl()
        } catch (t: Throwable) {
            Log.w(TAG, "v223 공유 링크 처리 실패: ${t.message}")
        }
    }

    /** 공유 문구 안에서 유튜브 링크(또는 11자 영상 ID)를 찾는다 */
    private fun extractYoutubeUrl(text: String): String {
        val s = text.trim()
        if (s.isEmpty()) return ""
        val m = Regex("https?://[^\\s]+").find(s)
        if (m != null) {
            val u = m.value
            if (u.contains("youtu.be/") || u.contains("youtube.com/watch") || u.contains("youtube.com/shorts")
                || u.contains("youtube.com/embed") || u.contains("youtube.com/live") || u.contains("youtube.com/v/")) return u
        }
        if (Regex("^[A-Za-z0-9_-]{11}$").matches(s)) return s
        val v = Regex("[?&]v=([A-Za-z0-9_-]{11})").find(s)
        if (v != null) return v.groupValues[1]
        return ""
    }

    /** v279: 공유 문구 안에서 첫 http(s) 주소를 찾는다 (끝의 문장부호는 뗀다) */
    private fun extractAnyUrl(text: String): String {
        val t = text.trim()
        if (t.isEmpty()) return ""
        val m = Regex("https?://[^\\s\"'<>]+").find(t) ?: return ""
        return m.value.trimEnd('.', ',', ')', ']', '}', '!', '?', ';', ':')
    }

    /** v279: 페이지 부팅 뒤 window.jb279OnSharedUrl(url) 를 부른다 (없으면 조금 뒤 한 번 더) */
    private fun deliverSharedInspect() {
        val url = pendingSharedInspect
        if (url.isEmpty()) return
        pendingSharedInspect = ""
        val token = ++sharedInspectSent
        val esc = url.replace("\\", "\\\\").replace("'", "\\'")
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jb279OnSharedUrl === 'function'){ return window.jb279OnSharedUrl('$esc') ? 'ok' : 'no'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != sharedInspectSent) return@evaluateJavascript
                Log.i(TAG, "v279 공유 주소 전달: $r")
                if (r != null && r.contains("no") && pendingSharedInspect.isEmpty()) {
                    pendingSharedInspect = url
                    ui.postDelayed({ deliverSharedInspect() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v279 공유 주소 전달 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v435 📧 172번 — 메일 앱 [공유] → 예약 컨펌 메일 우선 분기
    //    · 공유 텍스트(제목+본문)에 예약 확인서 신호가 있으면 v279 주소 판독보다 먼저
    //      window.jbSharedMail.onReceive(text) 로 넘긴다 (앱이 없을 때는 queuedSharedMail 에 남아 pollSharedMail 로 꺼낸다)
    // =====================================================================

    /**
     * 공유한 텍스트가 예약 확인 메일인지 판별한다 (v435 172번)
     *  · OTA·항공사 브랜드 + 예약 신호, 또는 강한 예약 신호 2개 이상이면 확인서 메일로 본다
     *  · "무료취소" 같은 혜택 문구도 확인서 쪽 신호로 취급한다 (취소 확인서 판별은 웹 jbSharedMail 이 한다)
     */
    private fun isBookingConfirmationMail(text: String): Boolean {
        val t = text.trim()
        if (t.length < 24) return false
        val low = t.lowercase(Locale.ROOT)
        val brands = listOf(
            "agoda", "trip.com", "tripcom", "booking.com", "klook", "kkday", "expedia", "hotels.com",
            "airbnb", "airasia", "vietjet", "thaiairways", "thaiair", "koreanair", "jejuair", "jinair",
            "tway", "asiana", "yanolja", "myrealtrip", "12go", "getyourguide", "viator", "makemytrip"
        )
        val strong = listOf(
            "예약번호", "예약 번호", "예약확인", "예약 확인", "예약이 확정", "예약이 완료", "예약 완료", "예약 확정",
            "체크인", "체크아웃", "무료취소", "무료 취소", "탑승권", "e-ticket", "eticket",
            "confirmation number", "confirmation code", "booking confirmation", "reservation confirmation",
            "booking number", "reservation number", "booking reference", "reservation reference", "booking id",
            "itinerary", "voucher", "바우처", "check-in", "check in", "check-out", "check out",
            "booking confirmed", "reservation confirmed", "예약 내역", "예약 상세"
        )
        val weak = listOf(
            "hotel", "hostel", "resort", "flights", "flight", "호텔", "리조트", "숙소", "항공편", "항공권",
            "예약", "booking", "reservation", "탑승", "boarding", "gate", "terminal", "게이트"
        )
        val brand = brands.any { low.contains(it) }
        val s = strong.count { low.contains(it) }
        val w = weak.count { low.contains(it) }
        if (s >= 2) return true
        if (brand && s >= 1) return true
        if (s >= 1 && w >= 1) return true
        return false
    }

    /** v435 172번: 페이지 부팅 뒤 window.jbSharedMail.onReceive(text) 를 부른다 (없으면 0.7초 뒤 다시) */
    private fun deliverSharedMail() {
        val text = pendingSharedMail
        if (text.isEmpty()) return
        pendingSharedMail = ""
        if (sharedMailTries > 20) {
            // 20번 넘게 페이지가 준비되지 않았다 — queuedSharedMail 에 남겨 두어 다음 부팅 때 pollSharedMail() 로 꺼낸다
            pendingSharedMail = text
            Log.w(TAG, "v435 공유 메일 전달 보류 — pollSharedMail 대기")
            return
        }
        val token = ++sharedMailSent
        val jsArg = JSONObject.quote(text)
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(window.jbSharedMail && typeof window.jbSharedMail.onReceive === 'function'){ var r = window.jbSharedMail.onReceive(" + jsArg + "); return (r && r.ok) ? 'ok' : 'no'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != sharedMailSent) return@evaluateJavascript
                Log.i(TAG, "v435 공유 예약 메일 전달: $r")
                if (r == "\"ok\"") {
                    queuedSharedMail = ""
                    sharedMailTries = 0
                } else if (pendingSharedMail.isEmpty()) {
                    sharedMailTries++
                    pendingSharedMail = text
                    ui.postDelayed({ deliverSharedMail() }, 700)
                }
            }
        } catch (t: Throwable) {
            pendingSharedMail = text
            Log.w(TAG, "v435 공유 메일 전달 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v435 ✈️ 170번 — 공항 지오펜스 EXIT → WebView 브리지 · 위치 권한 안내
    //    · GeofencingClient 가 EXIT 를 올려 주면 dispatchAirportExit 이
    //      window.jbAirportTaxi.onAirportExit({ airportCode, lat, lng }) 를 부른다
    //    · 위치 권한은 앱 시작 시 묻지 않는다 — 사용자가 설정에서 기능을 켤 때만 7개 국어 안내 뒤 요청
    // =====================================================================

    /** Geofence EXIT(터미널 나옴) → WebView 의 window.jbAirportTaxi.onAirportExit(...) 호출 (페이지 전이면 pendingAirportExit 에 대기) */
    fun dispatchAirportExit(code: String, lat: Double?, lng: Double?): Boolean {
        return dispatchAirportEvent(code, lat, lng, "EXIT", "", false)
    }

    /** v437 170번: Geofence ENTER(공항 도착) → 같은 브리지 (payload.transition = "ENTER") */
    fun dispatchAirportEnter(code: String, lat: Double?, lng: Double?): Boolean {
        return dispatchAirportEvent(code, lat, lng, "ENTER", "", false)
    }

    /** v437 170번: 공항 지오펜스 ENTER/EXIT · 알림 액션([짐 찾았어 · 이동 수단 찾기]) 공통 전달 */
    private fun dispatchAirportEvent(code: String, lat: Double?, lng: Double?, transition: String, action: String, force: Boolean): Boolean {
        val rawCode = (code ?: "").trim().toUpperCase(Locale.ROOT)
        val safeCode = if (Regex("^[A-Z]{3}$").matches(rawCode)) rawCode else ""
        val la = if (lat != null && !lat.isNaN() && !lat.isInfinite() && lat >= -90.0 && lat <= 90.0) lat else null
        val ln = if (lng != null && !lng.isNaN() && !lng.isInfinite() && lng >= -180.0 && lng <= 180.0) lng else null
        if (safeCode.isEmpty() && (la == null || ln == null)) return false
        val o = JSONObject()
        if (safeCode.isNotEmpty()) o.put("airportCode", safeCode)
        if (la != null && ln != null) { o.put("lat", la); o.put("lng", ln) }
        val tr = if (transition == "ENTER") "ENTER" else "EXIT"
        o.put("transition", tr)
        if (action.isNotEmpty()) o.put("action", action)
        if (force) o.put("force", true)
        pendingAirportExit = o.toString()
        airportExitTries = 0
        Log.i(TAG, "v437 공항 이벤트: code=$safeCode transition=$tr action=$action force=$force lat=$la lng=$ln (pageLoaded=$pageLoaded)")
        if (pageLoaded) deliverAirportExit()
        return true
    }

    /** v435 170번: 페이지가 준비됐으면 window.jbAirportTaxi.onAirportExit(JSON) 호출 (없으면 0.7초 뒤 다시) */
    private fun deliverAirportExit() {
        val payload = pendingAirportExit
        if (payload.isEmpty() || !pageLoaded) return
        pendingAirportExit = ""
        if (airportExitTries > 20) {
            pendingAirportExit = payload
            Log.w(TAG, "v435 공항 이탈 전달 보류 — 페이지 준비 안 됨")
            return
        }
        val token = ++airportExitSent
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(window.jbAirportTaxi && typeof window.jbAirportTaxi.onAirportExit === 'function'){ window.jbAirportTaxi.onAirportExit(" + payload + "); return 'ok'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != airportExitSent) return@evaluateJavascript
                Log.i(TAG, "v435 공항 이탈 전달: $r")
                if (r == "\"ok\"") {
                    airportExitTries = 0
                } else if (pendingAirportExit.isEmpty()) {
                    airportExitTries++
                    pendingAirportExit = payload
                    ui.postDelayed({ deliverAirportExit() }, 700)
                }
            }
        } catch (t: Throwable) {
            pendingAirportExit = payload
            Log.w(TAG, "v435 공항 이탈 전달 실패: ${t.message}")
        }
    }

    /** v437 170번: 공항 지오펜스 알림(또는 [짐 찾았어 · 이동 수단 찾기] 액션)을 눌러 열렸으면 extra 로 같은 브리지를 부른다 */
    private fun airportExitFromIntent(intent: Intent?) {
        if (intent == null) return
        val code = try { intent.getStringExtra(AirportExitNotifier.EXTRA_CODE) ?: "" } catch (e: Exception) { "" }
        val tr = try { intent.getStringExtra(AirportExitNotifier.EXTRA_TRANSITION) ?: "EXIT" } catch (e: Exception) { "EXIT" }
        val act = try { intent.getStringExtra(AirportExitNotifier.EXTRA_ACTION) ?: "" } catch (e: Exception) { "" }
        if (code.isBlank() && act.isBlank()) return
        try { intent.removeExtra(AirportExitNotifier.EXTRA_CODE); intent.removeExtra(AirportExitNotifier.EXTRA_TRANSITION); intent.removeExtra(AirportExitNotifier.EXTRA_ACTION) } catch (e: Exception) { }
        val force = act == AirportExitNotifier.ACTION_TRANSPORT
        dispatchAirportEvent(code, null, null, tr, act, force)
    }

    /** v435 170번: 앱 시작 — 토글이 켜져 있고 위치 권한이 이미 있을 때만 조용히 등록한다 (권한 창은 띄우지 않는다) */
    private fun airportGeofenceBoot() {
        try {
            val on = airportPrefs.getBoolean("on", true)
            if (!on) return
            if (AirportGeofenceManager.hasForegroundLocation(this)) AirportGeofenceManager.register(this)
        } catch (t: Throwable) {
            Log.w(TAG, "v435 geofence boot: ${t.message}")
        }
    }

    /** v435 170번: 웹 토글 동기화(앱 시작 · 토글 끔) — 권한 창을 띄우지 않는다 */
    private fun setAirportGeofenceEnabledFromWeb(on: Boolean): Boolean {
        return try {
            airportPrefs.edit().putBoolean("on", on).apply()
            if (!on) {
                AirportGeofenceManager.unregister(this)
            } else if (AirportGeofenceManager.hasForegroundLocation(this)) {
                AirportGeofenceManager.register(this)
            }
            true
        } catch (t: Throwable) {
            Log.w(TAG, "v435 geofence sync: ${t.message}")
            false
        }
    }

    /** v435 170번: 사용자가 설정에서 공항 도착 택시 도우미를 켰을 때 — 필요하면 7개 국어 안내 뒤 위치 권한을 묻는다 */
    private fun enableAirportGeofenceFromWeb(): Boolean {
        ui.post {
            try { askAirportGeofencePermission() } catch (t: Throwable) { Log.w(TAG, "v435 geofence prompt: ${t.message}") }
        }
        return true
    }

    private fun askAirportGeofencePermission() {
        airportPrefs.edit().putBoolean("on", true).apply()
        val lang = airportLang435()
        if (!AirportGeofenceManager.hasForegroundLocation(this)) {
            showAirportPermDialog(AirportGeofenceTexts.title(lang), AirportGeofenceTexts.foreground(lang)) {
                try {
                    requestPermissions(
                        arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION),
                        REQ_AIRPORT_FG
                    )
                } catch (t: Throwable) { Log.w(TAG, "v435 fg perm req: ${t.message}") }
            }
            return
        }
        afterAirportForegroundGranted()
    }

    /** 전면 위치 권한이 생기면 바로 등록하고, Android 10+ 에서는 "항상 허용"(배경 위치)을 한 번 더 안내한다 */
    private fun afterAirportForegroundGranted() {
        val lang = airportLang435()
        AirportGeofenceManager.register(this)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && !AirportGeofenceManager.hasBackgroundLocation(this)) {
            showAirportPermDialog(AirportGeofenceTexts.title(lang), AirportGeofenceTexts.background(lang)) {
                try {
                    requestPermissions(arrayOf(Manifest.permission.ACCESS_BACKGROUND_LOCATION), REQ_AIRPORT_BG)
                } catch (t: Throwable) { Log.w(TAG, "v435 bg perm req: ${t.message}") }
            }
        }
    }

    private fun showAirportPermDialog(title: String, message: String, onOk: () -> Unit) {
        try {
            val lang = airportLang435()
            AlertDialog.Builder(this)
                .setTitle(title)
                .setMessage(message)
                .setPositiveButton(AirportGeofenceTexts.ok(lang)) { _, _ -> onOk() }
                .setNegativeButton(AirportGeofenceTexts.cancel(lang), null)
                .show()
        } catch (t: Throwable) {
            Log.w(TAG, "v435 perm dialog: ${t.message}")
        }
    }

    /** v435 170번: 안내 문구 언어 — 기기 언어가 7개 국어(ko/en/ja/zh/th/vi/es)면 그 언어, 아니면 한국어 */
    private fun airportLang435(): String {
        val l = try { Locale.getDefault().language.lowercase(Locale.ROOT) } catch (e: Exception) { "ko" }
        return when (l) {
            "ko", "en", "ja", "zh", "th", "vi", "es" -> l
            else -> "ko"
        }
    }

    /** 페이지 부팅 뒤 window.jb223OnSharedUrl(url) 를 부른다 (없으면 조금 뒤 한 번 더) */
    private fun deliverSharedUrl() {
        if (!JB_YT_STUDY_ENABLED) { pendingSharedUrl = ""; return }   // v264: 숨김 중에는 페이지로 넘기지 않는다
        val url = pendingSharedUrl
        if (url.isEmpty()) return
        pendingSharedUrl = ""
        val token = ++sharedUrlSent
        val esc = url.replace("\\", "\\\\").replace("'", "\\'")
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jb223OnSharedUrl === 'function'){ return window.jb223OnSharedUrl('$esc') ? 'ok' : 'no'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != sharedUrlSent) return@evaluateJavascript
                Log.i(TAG, "v223 공유 링크 전달: $r")
                if (r != null && r.contains("no") && pendingSharedUrl.isEmpty()) {
                    pendingSharedUrl = url
                    ui.postDelayed({ deliverSharedUrl() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v223 공유 링크 전달 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v280 🆘 SOS 홈 화면 바로가기 — junebee://sos?sos=1 · extra · ShortcutManager.requestPinShortcut
    // =====================================================================

    /** 홈 화면 SOS 바로가기·딥링크로 열렸는지 확인해 두고, 페이지가 준비됐으면 바로 넘긴다 */
    private fun sosShortcutFromIntent(intent: Intent?) {
        if (intent == null) return
        val hit = try {
            val d = intent.data
            (d != null && d.getQueryParameter("sos") == "1") ||
                intent.getBooleanExtra(EXTRA_SOS_SHORTCUT, false) ||
                intent.getStringExtra("sos") == "1"
        } catch (e: Exception) { false }
        if (!hit) return
        pendingSosShortcut = true
        try { intent.removeExtra(EXTRA_SOS_SHORTCUT); intent.removeExtra("sos") } catch (e: Exception) { }
        Log.i(TAG, "v280 SOS 바로가기 열림 (pageLoaded=$pageLoaded)")
        if (pageLoaded) deliverSosShortcut()
    }

    /** 페이지 부팅 뒤 window.jb280OpenSosFromShortcut() 을 부른다 (응답 없으면 0.7초 뒤 한 번 더) */
    private fun deliverSosShortcut() {
        if (!pendingSosShortcut) return
        val token = ++sosShortcutSent
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jb280OpenSosFromShortcut === 'function'){ return window.jb280OpenSosFromShortcut() ? 'ok' : 'no'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != sosShortcutSent) return@evaluateJavascript
                Log.i(TAG, "v280 SOS 바로가기 전달: $r")
                if (r != null && r.contains("ok")) {
                    pendingSosShortcut = false
                } else if (pendingSosShortcut) {
                    ui.postDelayed({ deliverSosShortcut() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v280 SOS 바로가기 전달 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v348 🐝 BeeChat 바로가기 · 알림 딥링크 (junebee://beechat?…) · FCM 포그라운드 전달
    // =====================================================================

    /** BeeChat 바로가기/알림으로 열렸는지 확인해 두고, 페이지가 준비됐으면 바로 넘긴다 */
    private fun messengerShortcutFromIntent(intent: Intent?) {
        if (intent == null) return
        if (!BeeChatShortcut.isFromShortcut(intent)) return
        pendingMessengerShortcut = true
        messengerShortcutQuery = BeeChatShortcut.queryOf(intent)
        try { intent.removeExtra(EXTRA_MESSENGER_SHORTCUT) } catch (e: Exception) { }
        Log.i(TAG, "v348 BeeChat 바로가기 열림 (pageLoaded=$pageLoaded q=$messengerShortcutQuery)")
        if (pageLoaded) deliverMessengerShortcut()
    }

    /** v372: 페이지가 새로 뜰 때 콜드 스타트(설정 메인)인지 복원(방금 화면 유지)인지 전한다 · 응답 없으면 0.7초 뒤 한 번 더 */
    private fun deliverV372PageLoad() {
        val fresh = if (v372FreshLaunch) "true" else "false"
        val token = ++v372PageLoadSent
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jb372OnPageLoad === 'function'){ return window.jb372OnPageLoad(" + fresh + "); } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != v372PageLoadSent) return@evaluateJavascript
                Log.i(TAG, "v372 페이지 로드 모드 fresh=$fresh → $r")
                if (r != null && (r.contains("fresh") || r.contains("restore") || r.contains("deeplink") || r.contains("none"))) {
                    if (v372FreshLaunch) v372FreshLaunch = false
                } else {
                    ui.postDelayed({ deliverV372PageLoad() }, 700)
                }
            }
        } catch (t: Throwable) { Log.w(TAG, "v372 페이지 로드 모드 전달 실패: ${t.message}") }
    }

    /** v372: 능동 조회한 FCM 토큰을 페이지에 알린다 → JS 가 /ch3/push/register 제출 */
    private fun deliverV372FcmToken() {
        val tok = v372FcmToken.ifBlank { BeeChatPush.token(this) }
        if (tok.isBlank()) return
        val q = org.json.JSONObject.quote(tok)
        try {
            webView.evaluateJavascript("(function(){try{return (window.jb372OnFcmToken && window.jb372OnFcmToken(" + q + ")) ? 'ok' : 'no';}catch(e){return 'err';}})()") { r ->
                Log.i(TAG, "v372 FCM 토큰 → JS: $r")
            }
        } catch (t: Throwable) { Log.w(TAG, "v372 FCM 토큰 전달 실패: ${t.message}") }
    }

    /** 페이지 부팅 뒤 window.jb342OpenBeeChatFromShortcut(query) 를 부른다 (응답 없으면 0.7초 뒤 다시) */
    private fun deliverMessengerShortcut() {
        if (!pendingMessengerShortcut) return
        val token = ++messengerShortcutSent
        val q = org.json.JSONObject.quote(messengerShortcutQuery)
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jb342OpenBeeChatFromShortcut === 'function'){ return window.jb342OpenBeeChatFromShortcut(" + q + ") ? 'ok' : 'no'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != messengerShortcutSent) return@evaluateJavascript
                Log.i(TAG, "v348 BeeChat 바로가기 전달: $r")
                if (r != null && r.contains("ok")) {
                    pendingMessengerShortcut = false
                } else if (pendingMessengerShortcut) {
                    ui.postDelayed({ deliverMessengerShortcut() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v348 BeeChat 바로가기 전달 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v360 🔔 항공권 가격 알림 탭 → 특가 목록 + 노선 상세 (FlightPriceAlertWorker)
    // =====================================================================

    /** 가격 알림을 눌러 열렸는지 확인해 두고, 페이지가 준비됐으면 바로 넘긴다 */
    private fun flightPriceAlertFromIntent(intent: Intent?) {
        if (intent == null) return
        val hit = try { intent.getBooleanExtra(FlightPriceAlertWorker.EXTRA_OPEN_FLIGHTS, false) } catch (e: Exception) { false }
        if (!hit) return
        pendingOpenFlights = true
        pendingFlightsOrigin = try { intent.getStringExtra(FlightPriceAlertWorker.EXTRA_ORIGIN) ?: "PUS" } catch (e: Exception) { "PUS" }
        pendingFlightsDest = try { intent.getStringExtra(FlightPriceAlertWorker.EXTRA_DEST) ?: "" } catch (e: Exception) { "" }
        pendingFlightsDepart = try { intent.getStringExtra(FlightPriceAlertWorker.EXTRA_DEPART) ?: "" } catch (e: Exception) { "" }
        try {
            intent.removeExtra(FlightPriceAlertWorker.EXTRA_OPEN_FLIGHTS)
            intent.removeExtra(FlightPriceAlertWorker.EXTRA_ORIGIN)
            intent.removeExtra(FlightPriceAlertWorker.EXTRA_DEST)
            intent.removeExtra(FlightPriceAlertWorker.EXTRA_DEPART)
        } catch (e: Exception) { }
        Log.i(TAG, "v360 항공권 가격 알림 열림 (pageLoaded=$pageLoaded origin=$pendingFlightsOrigin dest=$pendingFlightsDest)")
        if (pageLoaded) deliverOpenFlights()
    }

    /** 페이지 부팅 뒤 window.jb360OpenFlights(origin, dest, departDate) 를 부른다 (응답 없으면 0.7초 뒤 다시) */
    private fun deliverOpenFlights() {
        if (!pendingOpenFlights) return
        val token = ++openFlightsSent
        val o = org.json.JSONObject.quote(pendingFlightsOrigin)
        val d = org.json.JSONObject.quote(pendingFlightsDest)
        val dt = org.json.JSONObject.quote(pendingFlightsDepart)
        try {
            webView.evaluateJavascript(
                "(function(){ try { if(typeof window.jb360OpenFlights === 'function'){ window.jb360OpenFlights(" + o + "," + d + "," + dt + "); return 'ok'; } return 'no'; } catch(e){ return 'err'; } })()"
            ) { r ->
                if (token != openFlightsSent) return@evaluateJavascript
                Log.i(TAG, "v360 항공권 가격 알림 전달: $r")
                if (r != null && r.contains("ok")) {
                    pendingOpenFlights = false
                } else if (pendingOpenFlights) {
                    ui.postDelayed({ deliverOpenFlights() }, 700)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v360 항공권 가격 알림 전달 실패: ${t.message}")
        }
    }

    /** FCM 이 앱 앞일 때 넘기는 JS: window.jb342OnPush(json) */
    private fun deliverBeeChatPush(json: String) {
        ui.post {
            try {
                webView.evaluateJavascript(
                    "window.jb342OnPush && window.jb342OnPush(" + org.json.JSONObject.quote(json) + ");", null
                )
            } catch (t: Throwable) { Log.w(TAG, "v348 BeeChat 푸시 전달 실패: ${t.message}") }
        }
    }

    /** 로그인/전화/토큰 결과를 JS 로: window.jb342AuthResult(json) */
    private fun postBeeChatAuthResult(json: String) {
        ui.post {
            try {
                webView.evaluateJavascript(
                    "window.jb342AuthResult && window.jb342AuthResult(" + org.json.JSONObject.quote(json) + ");", null
                )
            } catch (t: Throwable) { Log.w(TAG, "v348 BeeChat 인증 결과 전달 실패: ${t.message}") }
        }
    }

    // =====================================================================
    //  v128: 앱 다리(AndroidBridge) 살아 있는지 확인 → 끊겼으면 다시 붙인다
    // =====================================================================

    /**
     * 페이지가 보는 다리(window.AndroidBridge · window.AndroidNative.ok)가 살아 있는지 확인한다.
     * 살아 있지 않으면 다시 붙이고 페이지를 새로 띄운다.
     */
    private fun verifyBridge(reason: String) {
        if (!pageLoaded) return
        if (bridgeRepairs >= MAX_BRIDGE_REPAIRS) return
        val token = ++bridgeProbeToken
        var replied = false
        try {
            webView.evaluateJavascript(BRIDGE_ALIVE_JS) { r ->
                if (token != bridgeProbeToken) return@evaluateJavascript
                replied = true
                val alive = (r == "true" || r == "\"true\"")
                if (alive) {
                    Log.i(TAG, "앱 다리 정상 ($reason)")
                } else {
                    Log.w(TAG, "앱 다리 끊김 ($reason) 응답=$r")
                    repairBridge(reason)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "앱 다리 확인 실패 ($reason): ${t.message}")
            repairBridge(reason)
            return
        }
        // 렌더러가 죽어 있으면 콜백이 영영 안 온다 — 2초 뒤에도 응답이 없으면 끊긴 것으로 본다
        // (긴 번역·사진 처리로 JS 가 잠깐 바쁜 것과 구별하려고 넉넉히 둔다)
        ui.postDelayed({
            if (token == bridgeProbeToken && !replied) {
                Log.w(TAG, "앱 다리 응답 없음 ($reason) — 다시 붙인다")
                repairBridge(reason + "_timeout")
            }
        }, 2000)
    }

    /** 다리를 떼었다 다시 붙이고 페이지를 새로 띄운다. 한 화면에서 최대 MAX_BRIDGE_REPAIRS 번까지. */
    private fun repairBridge(reason: String) {
        if (bridgeRepairs >= MAX_BRIDGE_REPAIRS) {
            Log.w(TAG, "앱 다리 복구 한도 도달 (${MAX_BRIDGE_REPAIRS}회) — 페이지 진단 코드를 본다 ($reason)")
            return
        }
        bridgeRepairs++
        bridgeProbeToken++                      // 늦게 오는 확인 응답은 버린다
        pageLoaded = false                      // 새로 로드가 끝날 때까지 기다린다
        Log.i(TAG, "앱 다리 복구 #${bridgeRepairs} ($reason)")
        try {
            webView.removeJavascriptInterface("AndroidBridge")
        } catch (e: Exception) {
            // 무시
        }
        try {
            webView.addJavascriptInterface(JsBridge(), "AndroidBridge")
        } catch (e: Exception) {
            Log.w(TAG, "다리 다시 붙이기 실패: ${e.message}")
        }
        try {
            webView.loadUrl(PAGE_URL)
        } catch (t: Throwable) {
            Log.w(TAG, "페이지 다시 띄우기 실패: ${t.message}")
            ui.postDelayed({ recreate() }, 200)
        }
    }

    /** v433 169: 창이 화면에 실제로 붙은 뒤 첫 생명주기 콜백 — onCreate 때 버려진 숨김 요청을 여기서 다시 넣는다 */
    override fun onStart() {
        super.onStart()
        if (immersiveNavOn) applyImmersiveNavBar423()
        scheduleImmersiveRehide(200L)
    }

    /** v433 169: 포커스를 얻는 순간이 API 30+ InsetsController 가 실제로 동작하는 시점 — 상태바·내비바를 다시 숨긴다 */
    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus && immersiveNavOn) {
            applyImmersiveNavBar423()
            scheduleImmersiveRehide(200L)
        }
    }

    /** v433 169: 회전(가로↔세로)으로 시스템 바가 되살아나면 다시 숨긴다 */
    override fun onConfigurationChanged(newConfig: android.content.res.Configuration) {
        super.onConfigurationChanged(newConfig)
        if (immersiveNavOn) {
            applyImmersiveNavBar423()
            scheduleImmersiveRehide(200L)
        }
    }

    override fun onResume() {
        super.onResume()
        pageResumed = true
        jbTrace("onResume")
        // v348 🐝 앱이 화면 앞일 때 FCM 을 알림 대신 JS 로 바로 넘긴다
        try { BeeChatPush.foregroundSink = { json -> deliverBeeChatPush(json) } } catch (t: Throwable) { }
        // v189: 카메라 앱 등에 다녀오는 사이 화면 엔진이 죽어 있었으면 여기서 다시 만든다
        if (rendererDeadPending) {
            rendererDeadPending = false
            ui.postDelayed({
                try {
                    recreate()
                } catch (e: Exception) {
                    Log.w(TAG, "v189 recreate 실패: ${e.message}")
                }
            }, 120L)
            return
        }
        // v128: 돌아왔을 때 상단 로고 여백을 다시 맞춘다 (백그라운드에서 여백이 0 이 될 수 있다)
        reapplyStatusBarInset()
        // v433 169: 다른 화면·대화상자에서 돌아오면 상태바·내비게이션 바가 다시 떠 있을 수 있어 다시 숨긴다
        if (immersiveNavOn) applyImmersiveNavBar423()
        scheduleImmersiveRehide(200L)
        // 앱으로 다시 돌아오면 구글 인식기를 한 번 더 믿어 본다 (whisper 만 쓰던 상태를 풀어 준다)
        recognizerUnavailable = false
        recognizerFails = 0
        try {
            webView.onResume()
            if (earphoneMode) webView.resumeTimers()     // v230: 화면 꺼짐 중에도 JS 타이머 유지
        } catch (e: Exception) {
            // 무시
        }
        // v135: 돌아왔을 때는 통화(SCO) 라우팅을 걸지 않는다 — 앱을 켜 둔 동안 이어폰 음악이 계속 나오게.
        //   이어폰 마이크는 실제로 '듣기를 시작할 때'(beginListen → acquireBluetoothMic)만 켠다.
        // v230: 이어폰 모드에서는 듣기(SCO)·읽기(A2DP)가 자동 스위칭하므로 화면을 다시 켜도 SCO 를 풀지 않는다
        if (!earphoneMode) releaseBluetoothMic(force = true)
        // 폰 블루투스가 켜졌는지 꺼졌는지 돌아올 때마다 페이지에 알려 준다
        registerBtReceiver()
        emitBtState()
        // 다른 앱에서 돌아오면 페이지가 자동 대화 모드를 되살린다
        try {
            webView.evaluateJavascript("window.__onAppResume && window.__onAppResume()", null)
        } catch (e: Exception) {
            // 무시
        }
        // v243 🔋 배터리 절전 제외 설정에서 돌아오면 이어폰 시트의 '지금 상태'를 다시 그린다
        try {
            webView.evaluateJavascript("try{window.jb243BattPaint&&window.jb243BattPaint()}catch(e){}", null)
        } catch (e: Exception) {
            // 무시
        }
        // v128: 다른 앱(카톡 등)에 갔다 오면 다리가 끊겨 있을 수 있다 — 살아 있는지 확인하고 끊겼으면 다시 붙인다
        ui.postDelayed({ verifyBridge("resume") }, 400)
        // v282: 🐝 PRO 플로팅 배지는 다른 앱 위에 뜨는 아이콘이라 앱 화면(쪽지·팝업 .procard 포함) 위에 겹치면 안 된다.
        //   앱이 앞에 있는 동안 숨기고, 다른 앱으로 나가면 onPause 에서 다시 보여 준다.
        //   syncFloatingBubble 보다 먼저 알려야 새로 시작할 때도 숨은 채로 만든다.
        FloatingBubbleService.notifyAppForeground(this, true)
        // v171: 🫧 플로팅 대기 아이콘 — 권한 설정 화면에서 돌아왔을 때 등, 켜 둔 상태면 다른 앱 위에 띄운다
        syncFloatingBubble()
    }

    private var overlayWasGranted = false

    /** v171: 저장된 토글(pref)과 SYSTEM_ALERT_WINDOW 권한을 보고 플로팅 아이콘 서비스를 맞춘다.
     *  v311: 앱 시작·onResume 마다 — 켜 둔 상태(pref=true)이고 권한이 있으면(서비스가 죽어 있었어도)
     *        자동으로 다시 시작해 아이콘이 바로 뜨게 복구한다. 권한이 새로 허용되면 이번 세션 껐던 표시도 푼다. */
    private fun syncFloatingBubble() {
        try {
            // v357: 플로팅 대기 아이콘 기본값은 꺼짐 — 사용자가 직접 켜서 저장한 값(true)만 따른다
            val want = aiPrefs.getBoolean(KEY_FLOATING_BUBBLE, false)
            val can = FloatingBubbleService.canDraw(this)
            // v311: 권한이 새로 허용되면(설정 화면에서 돌아옴) 이번만 껐음 표시를 풀고 자동으로 띄운다
            if (can && !overlayWasGranted) FloatingBubbleService.dismissedForSession = false
            overlayWasGranted = can
            // v185: 사용자가 아이콘을 이번만 껐으면(dismissedForSession) 화면을 옮겼다 돌아와도 다시 띄우지 않는다
            if (FloatingBubbleService.dismissedForSession) {
                if (FloatingBubbleService.running) FloatingBubbleService.stop(this)
                return
            }
            if (want && can) {
                if (!FloatingBubbleService.isAlive()) FloatingBubbleService.start(this)
            } else if ((!want || !can) && FloatingBubbleService.running) {
                FloatingBubbleService.stop(this)
            }
        } catch (e: Exception) {
            Log.w(TAG, "플로팅 아이콘 동기화 실패: ${e.message}")
        }
    }

    /* ==== v194 🫧 설치 뒤 처음 한 번 — '다른 앱 위에 표시' 권한 안내 ====
       준 요청(2026-12-17): "처음 앱 설치할 때 바로 다른 앱 위에 허용 띄워 줄 수도 있어?"
         · 이 화면이 처음 뜬 뒤 한 번만 묻는다 (jb_ai_prefs 의 overlay_prompted_v194)
         · 이미 권한이 있으면 묻지 않고, 물어봤으면 다시는 묻지 않는다
         · '허용하러 가기' → 설정의 '다른 앱 위에 표시' → 돌아오면 onResume → syncFloatingBubble() 이 아이콘을 띄운다
         · '나중에' → 그대로 두고, 헤더의 🫧 플로팅 단추를 직접 켜면 그때 설정 화면이 열린다 */
    @Volatile private var overlayPromptDone = false

    @Suppress("unused")   // v357: 자동 호출 제거 — 권한 안내는 유저가 버튼을 눌렀을 때만(setFloatingBubbleEnabled)
    private fun maybeAskOverlayPermission() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return
        if (overlayPromptDone) return
        overlayPromptDone = true
        try {
            if (FloatingBubbleService.canDraw(this)) {
                aiPrefs.edit().putBoolean(KEY_OVERLAY_PROMPTED, true).apply()
                return
            }
            if (aiPrefs.getBoolean(KEY_OVERLAY_PROMPTED, false)) return
            // 물어보기 전에 먼저 적어 둔다 — 대화상자를 띄우지 못하는 기기에서도 다시 물지 않게
            aiPrefs.edit().putBoolean(KEY_OVERLAY_PROMPTED, true).apply()
            AlertDialog.Builder(this)
                .setTitle(getString(R.string.overlay_title))
                .setMessage(getString(R.string.overlay_msg))
                .setPositiveButton(getString(R.string.overlay_go)) { _, _ -> openOverlayPermissionSettings() }
                .setNegativeButton(getString(R.string.overlay_later), null)
                .setCancelable(true)
                .show()
        } catch (t: Throwable) {
            Log.w(TAG, "'다른 앱 위에 표시' 안내 열기 실패: ${t.message}")
        }
    }

    /** '다른 앱 위에 표시' 설정 화면으로 보낸다 (화면이 없는 기기에서는 목록으로). */
    private fun openOverlayPermissionSettings() {
        try {
            val i = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName"))
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            startActivity(i)
        } catch (t: Throwable) {
            Log.w(TAG, "'다른 앱 위에 표시' 설정 열기 실패: ${t.message}")
            try {
                startActivity(
                    Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION)
                        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                )
            } catch (e: Exception) {
                Log.w(TAG, "'다른 앱 위에 표시' 목록도 열 수 없음: ${e.message}")
            }
        }
    }

    override fun onPause() {
        pageResumed = false
        jbTrace("onPause")
        // v348 🐝 백그라운드로 가면 BeeChatMessagingService 가 알림으로 띄운다
        try { BeeChatPush.foregroundSink = null } catch (t: Throwable) { }
        // v282: 다른 앱으로 나가면 🐝 PRO 플로팅 배지를 다시 보여 준다 (앱 안 팝업 위에 겹치지 않게 onResume 에서 숨겼다)
        FloatingBubbleService.notifyAppForeground(this, false)
        // 다른 앱으로 전환할 때 마이크·라이브 카메라를 정리한다 (다른 앱과 부딪히지 않게)
        // v157: 창을 닫거나 뒤로가기로 앱을 나갈 때도 읽던 AI 설명(TTS)이 남지 않게 여기서 바로 끊는다.
        //   (웹 쪽 window.__onAppPause 가 늦게 돌거나 WebView 가 곧 사라지는 순간에도 확실히 멈추게 하는 안전 가드)
        // v221 🎧 이어폰 모드 PRO — 화면을 꺼도(주머니 속에서도) Deepgram 스트리밍·TTS 가 이어지도록
        //   이어폰 모드인 동안에는 onPause 에서 마이크·TTS·포커스를 끊지 않는다 (WakeLock 은 EarphoneForegroundService 가 잡는다)
        if (!earphoneMode) {
            try {
                speakStopSeq.incrementAndGet()
            } catch (e: Exception) {
                Log.w(TAG, "onPause stop seq: ${e.message}")
            }
            try {
                if (tts != null) tts?.stop()
            } catch (e: Exception) {
                Log.w(TAG, "onPause tts stop: ${e.message}")
            }
            // v177: 화면을 벗어나면 읽기 상태를 내린다 (v197: 음량은 건드리지 않으므로 되돌릴 것도 없다)
            ttsBusy = false
        }
        if (!earphoneMode) {
            try {
                webView.evaluateJavascript("window.__onAppPause && window.__onAppPause()", null)
            } catch (e: Exception) {
                Log.w(TAG, "onPause cleanup: ${e.message}")
            }
        } else {
            // v230: 🎧 이어폰 모드 — 화면이 꺼져도 JS 타이머·렌더러가 멈추지 않게 __onAppPause 를 부르지 않고
            //   WebView 타이머를 되살려 둔다. 1.5초 뒤에도 JS 가 다음 듣기를 시작하지 않았으면 워치독이 깨운다
            try { webView.onResume() } catch (e: Exception) { }
            try { webView.resumeTimers() } catch (e: Exception) { }
            scheduleEarphoneWatchdog("onPause")
        }
        if (!earphoneMode) {
            // v201: 화면을 벗어나면 Deepgram 직접 마이크도 그 자리에서 닫는다 (마이크를 잡고 있지 않게)
            try {
                deepgramSpeech?.cancel()
            } catch (e: Exception) {
                Log.w(TAG, "onPause deepgram cancel: ${e.message}")
            }
            /* v337 ⚡ 앱을 벗어나면 warm 선연결도 즉시 닫는다 */
            try {
                deepgramSpeech?.setKeepAlive(false)
            } catch (e: Exception) {
                Log.w(TAG, "onPause deepgram keepAlive off: ${e.message}")
            }
            try {
                webView.onPause()
            } catch (e: Exception) {
                // 무시
            }
        }
        /* v250 🎧 블루투스 리시버는 onDestroy 까지 유지한다 (이어폰 모드 화면 꺼짐 중에도 BT 껐다 켜기를 받는다) */
        if (!earphoneMode) {
            // v135: 화면을 벗어나면 이어폰 통화 라우팅과 오디오 포커스를 반드시 풀어 둔다 (음악·통화와 부딪히지 않게)
            releaseBluetoothMic(force = true)
            abandonDuckFocus()          // v148: 덕킹도 함께 돌려준다 (백그라운드에서 음악이 숙인 채로 남지 않게)
            abandonAudioFocus(force = true)
        }
        super.onPause()
    }

    override fun onDestroy() {
        // v435 ✈️ 공항 지오펜스 리시버가 죽은 Activity 로 넘기지 않게
        if (instance === this) instance = null
        srGeneration++
        try {
            if (earphoneHostRef?.get() === this) earphoneHostRef = null
        } catch (e0: Exception) { }
        bridgeProbeToken++
        pageLoaded = false
        // v221: 이어폰 모드 서비스·WakeLock · SOS 사이렌 · 스테레오 재생 정리
        try { EarphoneForegroundService.stop(this) } catch (e: Exception) { }
        try { YoutubeAudioCaptureService.stop(this) } catch (e: Exception) { }   // v232 내부 오디오 캡처 정리
        try { sirenStop() } catch (e: Exception) { }
        try { stopStereoPlayback() } catch (e: Exception) { }
        try { stopEarCue() } catch (e: Exception) { }     // v230: 턴 알림음 정리
        try { stopVoiceClipNow() } catch (e: Exception) { }
        try { releaseVoiceClipPlayers() } catch (e: Exception) { }   // v326: 캐시한 클립 MediaPlayer 정리
        try { ui.removeCallbacks(autoScoGuardRunnable) } catch (e: Exception) { }   // v326 🛡️ noSco 안전장치 정지
        try { stopPauseMusicNow(); pauseMusic?.release(); pauseMusic = null } catch (e: Exception) { }   // v325: 대기 음악·Speak 큐 정리
        try { unregisterAudioRouteCallback() } catch (e: Exception) { }   // v318: AudioDeviceCallback 해제
        try { stopAutoMediaSession() } catch (e: Exception) { }          // v318: 자동모드 MediaSession 해제
        cancelEarphoneWatchdog()
        stopEarphoneCallWatch()                             // v237 📞 통화 감시 정리
        stopEarphonePulse()                                 // v243 📴 화면 꺼짐 펄스 정리
        earphonePausedByCall = false
        unregisterBtReceiver()
        try {
            speech?.cancel()
        } catch (e: Exception) {
            // 무시
        }
        speech = null
        // v201: Deepgram 직접 마이크도 함께 놓는다 (v337: warm 선연결도 닫는다)
        try {
            deepgramSpeech?.setKeepAlive(false)
        } catch (e: Exception) {
            // 무시
        }
        try {
            deepgramSpeech?.cancel()
        } catch (e: Exception) {
            // 무시
        }
        deepgramSpeech = null
        destroyRecognizer()
        WhisperEngine.release()
        pendingGeoRequest = null
        pendingGeoOrigin = null
        try {
            pendingMediaRequest?.deny()
        } catch (e: Exception) {
            // 이미 취소된 요청
        }
        pendingMediaRequest = null
        pendingCameraChooser = false
        finishFileChooser(null)
        closeOcrClients()
        // v135: 창이 닫히면 이어폰 통화 라우팅·오디오 포커스도 함께 정리한다
        releaseBluetoothMic(force = true)
        abandonDuckFocus()
        abandonAudioFocus(force = true)
        // v159: 🎙️ 녹음 중에 창이 닫히면 파일을 마무리하고, 듣던 녹음도 놓아준다
        try {
            val r = rec
            rec = null
            recFile = null
            recStartedAt = 0L
            if (r != null) {
                try { r.stop() } catch (e: Exception) { }
                try { r.reset() } catch (e: Exception) { }
                try { r.release() } catch (e: Exception) { }
            }
            stopRecPlayer()
        } catch (e: Exception) {
            // 무시
        }
        try {
            tts?.stop()
            tts?.shutdown()
        } catch (e: Exception) {
            // 무시
        }
        try { loudness?.release() } catch (e: Exception) { /* 무시 */ }
        loudness = null
        tts = null
        ttsReady = false
        for (t in translators.values) {
            try {
                t.close()
            } catch (e: Exception) {
                // 무시
            }
        }
        translators.clear()
        try {
            webView.removeJavascriptInterface("AndroidBridge")
            webView.destroy()
        } catch (e: Exception) {
            // 무시
        }
        // v176: 앱을 닫을 때 입국심사 인앱 브라우저도 같이 정리한다
        try { closeEntryWebView() } catch (e: Exception) { }
        // v225: 라이브 쇼핑·약국·면세 인앱 팝업 브라우저도 같이 정리한다
        try { closeAppBrowser() } catch (e: Exception) { }
        super.onDestroy()
    }

    // =====================================================================
    //  웹 페이지의 카메라 · 파일 선택
    // =====================================================================

    /** 사용자가 고르거나 찍은 사진을 페이지로 넘긴다. 넘길 게 없으면 null. */
    private fun finishFileChooser(uris: Array<Uri>?) {
        // v306: WebView 의 filePathCallback 은 반드시 메인 스레드에서 답해야 한다 — 다른 스레드면 메인으로 넘긴다
        if (Looper.myLooper() != Looper.getMainLooper()) {
            ui.post { finishFileChooser(uris) }
            return
        }
        val cb = filePathCallback
        filePathCallback = null
        jbTrace("finishFileChooser " + (uris?.size ?: 0) + "개" + (if (cb == null) " (콜백없음)" else ""))
        try {
            cb?.onReceiveValue(uris)
        } catch (e: Exception) {
            Log.w(TAG, "파일 선택 콜백 오류: ${e.message}")
        }
    }

    /* =====================================================================
       v190 📷 카메라 직통 — 페이지가 사진을 못 받았으면 앱이 직접 밀어 넣는다
         제보(2026-12-17, 화면 녹화 25초): "🍽️ 메뉴판 / 🧾 영수증 사진찍기 → 카메라로 찍고 ✓ →
           여행비서 화면으로는 멀쩡히 돌아오는데 그 뒤 아무 일도 안 일어난다" (크래시도 없었다)
           · 앱은 찍은 사진을 1200px 로 줄여 finishFileChooser 로 넘기고 있었다 — 그런데 페이지의
             #aiCamInput change 가 MIUI WebView 에서 유실되거나 filePathCallback 이 늦게/null 이면
             attachAiPhoto 가 영영 안 불려 "아무 일도 안 일어나는" 화면이 된다.
           · 페이지는 카메라를 열기 전에 window.jbPendingCamKind('menu'|'receipt'|'photo') 를 적어 두고,
             attachAiPhoto 가 불리면 그 값을 지운다. 그래서
               800ms 뒤에도 값이 남아 있으면 = 사진이 안 붙었다 → 줄인 사진을 dataURL 로 직접 넘긴다.
               값이 비어 있으면 = 이미 붙었다 → 아무 일도 하지 않는다 (사진이 두 번 붙지 않는다).
       ===================================================================== */
    private fun armCamFallback(path: String?, cbWasNull: Boolean) {
        val seq = ++camFallbackSeq
        jbTrace("cam:fallback 예약 800ms cb=" + (if (cbWasNull) "없음" else "있음") + " path=" + (path != null))
        ui.postDelayed({ camFallbackCheck(seq, path, 0) }, 800L)
    }

    private fun camFallbackCheck(seq: Int, path: String?, attempt: Int) {
        if (seq != camFallbackSeq) return                        // 더 새로운 촬영이 있으면 그쪽 몫이다
        if (path.isNullOrBlank()) { jbTrace("cam:fallback 건너뜀 — 축소본 경로 없음"); return }
        if (!pageLoaded) { jbTrace("cam:fallback 건너뜀 — 페이지 없음"); return }
        try {
            webView.evaluateJavascript("(window.jbCamState ? window.jbCamState() : '')") { raw ->
                val kind = (raw ?: "").trim().trim('"').substringBefore('|').trim()
                if (kind.isEmpty()) {
                    jbTrace("cam:fallback 불필요 — 페이지가 사진을 받음")
                    return@evaluateJavascript
                }
                jbTrace("cam:fallback 밀어 넣기 kind=" + kind + " try=" + (attempt + 1))
                pushCamShotToPage(seq, kind, path, attempt)
            }
        } catch (t: Throwable) {
            jbTrace("cam:fallback 확인 실패 " + t.javaClass.simpleName + ":" + t.message)
        }
    }

    /** 줄인 사진(shot_small_*.jpg)을 base64 dataURL 로 만들어 페이지의 window.jbFallbackCamShot 으로 넘긴다 */
    private fun pushCamShotToPage(seq: Int, kind: String, path: String, attempt: Int) {
        Thread {
            var script = ""
            try {
                val f = File(path)
                if (!f.exists() || f.length() <= 0L) {
                    jbTrace("cam:fallback 파일 없음 " + f.length() + "B")
                    return@Thread
                }
                if (f.length() > 3L * 1024L * 1024L) {
                    jbTrace("cam:fallback 너무 큼 " + f.length() + "B")
                    return@Thread
                }
                val b64 = android.util.Base64.encodeToString(f.readBytes(), android.util.Base64.NO_WRAP)
                val dataUrl = "data:image/jpeg;base64," + b64
                jbTrace("cam:fallback dataUrl " + dataUrl.length + "자 " + f.length() + "B")
                script = "window.jbFallbackCamShot && window.jbFallbackCamShot(" +
                        org.json.JSONObject.quote(dataUrl) + "," + org.json.JSONObject.quote(kind) + ")"
            } catch (t: Throwable) {
                jbTrace("cam:fallback 읽기 실패 " + t.javaClass.simpleName + ":" + t.message)
                return@Thread
            }
            val js = script
            ui.post {
                try {
                    webView.evaluateJavascript(js) { raw ->
                        val res = (raw ?: "").trim().trim('"')
                        jbTrace("cam:fallback 결과 " + (if (res.length > 70) res.substring(0, 70) else res))
                        if (!res.startsWith("ok") && attempt < 1 && seq == camFallbackSeq) {
                            ui.postDelayed({ camFallbackCheck(seq, path, attempt + 1) }, 1500L)
                        }
                    }
                } catch (t: Throwable) {
                    jbTrace("cam:fallback 주입 실패 " + t.javaClass.simpleName + ":" + t.message)
                }
            }
        }.start()
    }

    /**
     * 🖼️ 사진 올리기 · 앨범 — 저장소 권한 없이도 열리는 시스템 선택기
     * v306: `사진 여러 장 올리기`(<input type="file" multiple>) 다중 선택 —
     *   · Android 13(API 33)+ : Photo Picker (MediaStore.ACTION_PICK_IMAGES + EXTRA_PICK_IMAGES_MAX)
     *   · 하위 버전 : ACTION_OPEN_DOCUMENT + Intent.EXTRA_ALLOW_MULTIPLE
     *   결과는 onActivityResult(REQ_PICK_FILE) 에서 clipData 를 펼쳐 고른 사진을 모두 넘긴다.
     */
    private fun startPhotoPicker(multiple: Boolean = false): Boolean {
        /* v372: Android 13+ 는 한 장이든 여러 장이든 Photo Picker(ACTION_PICK_IMAGES)를 먼저 연다 —
           저장소 권한 없이 바로 열리고, 여러 장일 때만 최대 장 수를 붙인다 · 실패하면 예전 선택기로 폴백 */
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            try {
                val pick = Intent(MediaStore.ACTION_PICK_IMAGES).apply {
                    type = "image/*"
                    if (multiple) putExtra(MediaStore.EXTRA_PICK_IMAGES_MAX, MediaStore.getPickImagesMaxLimit())
                }
                startActivityForResult(pick, REQ_PICK_FILE)
                Log.i(TAG, "v372 Photo Picker 열기 (ACTION_PICK_IMAGES · multiple=" + multiple + ")")
                return true
            } catch (e: Exception) {
                Log.w(TAG, "v372 Photo Picker 열기 실패 → 예전 선택기로: ${e.message}")
            }
        }
        return startPhotoPickerLegacy(multiple)
    }

    private fun startPhotoPickerLegacy(multiple: Boolean): Boolean {
        val pick = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "image/*"
            if (multiple) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
        }
        return try {
            startActivityForResult(Intent.createChooser(pick, "사진 선택"), REQ_PICK_FILE)
            true
        } catch (e: Exception) {
            Log.w(TAG, "사진 선택기 열기 실패: ${e.message}")
            finishFileChooser(null)
            false
        }
    }

    /**
     * v226 🎵 내 음악 플레이어 — 폰에 저장된 음악 파일(audio MIME 전체)을 (여러 곡도) 고르는 시스템 문서 선택기.
     *   고른 결과는 onActivityResult(REQ_PICK_FILE) 에서 URI 들(clipData 포함)로 페이지에 넘긴다.
     */
    private fun startAudioPicker(multiple: Boolean = true): Boolean {
        val pick = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "audio/*"
            if (multiple) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
        }
        return try {
            startActivityForResult(Intent.createChooser(pick, "음악 선택"), REQ_PICK_FILE)
            true
        } catch (e: Exception) {
            Log.w(TAG, "음악 선택기 열기 실패: ${e.message}")
            finishFileChooser(null)
            false
        }
    }

    /**
     * v388 64번 🎞 GIF(움짤) · 짧은 MP4 선택기 — 문서 선택기로 image/gif · video/mp4 만 보여 주고
     * 고른 결과는 onActivityResult(REQ_PICK_FILE) 에서 clipData 를 펼쳐 페이지로 넘긴다.
     */
    private fun startMediaPicker(): Boolean {
        val pick = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "*/*"
            putExtra(Intent.EXTRA_MIME_TYPES, arrayOf("image/gif", "video/mp4"))
            putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
        }
        return try {
            startActivityForResult(Intent.createChooser(pick, "영상·GIF 선택"), REQ_PICK_FILE)
            true
        } catch (e: Exception) {
            Log.w(TAG, "v388 영상·GIF 선택기 열기 실패: ${e.message}")
            finishFileChooser(null)
            false
        }
    }

    /** 📷 카메라 번역 — 카메라 앱으로 찍어서 그 파일을 페이지로 넘긴다. */
    private fun startCameraCapture(): Boolean {
        return try {
            val dir = File(cacheDir, "cam")
            if (!dir.exists()) dir.mkdirs()
            val shot = File(dir, "shot_${System.currentTimeMillis()}.jpg")
            val uri = FileProvider.getUriForFile(this, "$packageName.fileprovider", shot)
            cameraOutputUri = uri
            cameraOutputPath = shot.absolutePath
            // v188: 카메라 앱이 앞에 있는 동안 이 프로세스가 죽어도 찍은 파일을 다시 찾을 수 있게 먼저 적어 둔다
            try {
                camPrefs.edit()
                    .putString("uri", uri.toString())
                    .putString("path", shot.absolutePath)
                    .putBoolean("chooser", pendingCameraChooser)
                    .apply()
            } catch (t: Throwable) { }
            val take = Intent(MediaStore.ACTION_IMAGE_CAPTURE).apply {
                putExtra(MediaStore.EXTRA_OUTPUT, uri)
                addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION or Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            jbTrace("카메라 앱 열기 path=" + (if (shot.absolutePath.length > 120) shot.absolutePath.substring(shot.absolutePath.length - 120) else shot.absolutePath))
            startActivityForResult(take, REQ_TAKE_PICTURE)
            true
        } catch (t: Throwable) {
            // v140: 권한(SecurityException)·카메라 앱 없음·파일 통로(FileProvider) 어느 것이 어긋나도
            //   앱이 꺼지지 않도록 Throwable 까지 잡는다. 찍을 카메라 앱이 없으면 사진 선택기로 넘어간다.
            Log.w(TAG, "카메라 열기 실패: ${t.message}")
            cameraOutputUri = null
            cameraOutputPath = null
            try { camPrefs.edit().clear().apply() } catch (t2: Throwable) { }
            if (!startPhotoPicker()) finishFileChooser(null)
            true                             // 콜백은 이미 넘겨받았다 — false 를 주면 페이지가 멈춘다
        }
    }

    @Deprecated("Activity 의 예전 결과 콜백 (startActivityForResult 와 짝)")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        // v189: 이 콜백 안에서 무슨 일이 생겨도 앱이 꺼지지 않게 통째로 감싼다
        //   (사진 찍고 확인을 누르는 순간 = 이 콜백이 도는 순간이다)
        try {
            super.onActivityResult(requestCode, resultCode, data)
        } catch (t: Throwable) {
            jbTrace("onActivityResult super 오류: " + t.message)
        }
        jbTrace("onActivityResult req=" + requestCode + " result=" + resultCode)
        try {
            handleActivityResult(requestCode, resultCode, data)
        } catch (t: Throwable) {
            jbTrace("onActivityResult 처리 오류: " + t.javaClass.simpleName + ":" + t.message)
            Log.w(TAG, "onActivityResult 처리 오류: ${t.message}")
            try { finishFileChooser(null) } catch (t2: Throwable) { }
        }
    }

    private fun handleActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        // v202: 여권·신분증 잠금 — 기기 화면 잠금(비밀번호·패턴) 확인 결과
        if (requestCode == REQ_PASS_UNLOCK) {
            postPassUnlockResult(if (resultCode == RESULT_OK) "ok" else "fail")
            return
        }
        when (requestCode) {
            REQ_TAKE_PICTURE -> {
                val uri = cameraOutputUri
                val origPath = cameraOutputPath
                cameraOutputUri = null
                cameraOutputPath = null
                // v188: 사진을 받아 왔으니 기기에 적어 둔 '찍는 중' 표시를 지운다
                try { camPrefs.edit().clear().apply() } catch (t: Throwable) { }
                val ok = resultCode == RESULT_OK && uri != null
                jbTrace("카메라 결과 ok=" + ok + " uri=" + (uri != null) + " result=" + resultCode)
                // v190: 원본 경로가 비었거나 파일이 비어 있는 경우를 그대로 남긴다 (FileProvider URI 만 남은 경우)
                if (uri != null) {
                    if (origPath.isNullOrBlank()) {
                        jbTrace("cam:원본 경로 없음 — URI 로만 진행")
                    } else {
                        try {
                            val of = File(origPath)
                            if (!of.exists()) jbTrace("cam:원본 파일 없음")
                            else if (of.length() <= 0L) jbTrace("cam:원본 파일 비어 있음 0B")
                            else jbTrace("cam:원본 " + of.length() + "B")
                        } catch (t: Throwable) { jbTrace("cam:원본 확인 실패 " + t.message) }
                    }
                }
                if (!ok) {
                    finishFileChooser(null)
                } else {
                    // v179: 카메라 원본(수천만 화소 · 5~12MB)을 그대로 WebView 에 넘기면 JS/WebView OOM 으로 앱이 꺼졌다.
                    //   백그라운드에서 최대 변 1200px 이하 · EXIF 회전 보정 · JPEG 85% 축소 파일(shot_small_*.jpg)을
                    //   만들어 그 가벼운 파일의 URI 를 finishFileChooser 로 넘긴다.
                    Thread {
                        var out: Uri? = null
                        try {
                            out = shrinkCameraShot(uri!!, origPath)
                        } catch (t: Throwable) {
                            Log.w(TAG, "사진 축소 실패: ${t.message}")
                        }
                        if (out == null) {
                            // 축소 실패 — 원본이 작을 때만(3MB 이하) 그대로 넘기고, 큰 파일은 OOM 을 막기 위해 넘기지 않는다
                            try {
                                val sz = origPath?.let { File(it).length() } ?: 0L
                                if (sz in 1L..3L * 1024L * 1024L) out = uri
                            } catch (t: Throwable) { }
                        }
                        val deliver = out
                        // v190: 페이지가 사진을 받을 자리(filePathCallback)가 있든 없든, 넘긴 뒤에 정말 붙었는지 확인한다
                        val fbPath = if (deliver != null) (lastSmallShotPath ?: origPath) else null
                        val cbNull = filePathCallback == null
                        jbTrace("사진 축소 " + (if (deliver != null) "ok" else "fail") + " cb=" + (!cbNull) +
                                (if (deliver != null) " 결과=" + deliver else ""))
                        // v188: 화면이 새로 만들어져 페이지가 사진을 받을 자리(filePathCallback)가 없어졌어도
                        //   축소본은 cacheDir/cam 에 남겨 두고(6시간 뒤 정리) 앱을 꺼뜨리지 않는다
                        if (deliver != null && cbNull) {
                            Log.i(TAG, "v188: 페이지가 다시 만들어져 사진을 넘길 자리가 없다 — 축소본을 캐시에 남긴다")
                        }
                        ui.post { finishFileChooser(if (deliver != null) arrayOf(deliver) else null) }
                        // v190: 800ms 뒤에도 페이지가 사진을 못 받았으면(dataURL 로 직접 밀어 넣어 메뉴판·영수증이 이어지게)
                        if (deliver != null) armCamFallback(fbPath, cbNull)
                        else jbTrace("cam:fallback 없음 — 넘길 사진이 없음")
                    }.start()
                }
            }
            REQ_PICK_FILE -> {
                // v226: 음악은 여러 곡을 한 번에 고를 수 있다 — clipData 를 펼쳐 모든 URI 를 넘긴다
                val uris = ArrayList<Uri>()
                if (resultCode == RESULT_OK) {
                    val d = data
                    val clip = d?.clipData
                    if (clip != null && clip.itemCount > 0) {
                        for (i in 0 until clip.itemCount) {
                            val u = clip.getItemAt(i)?.uri
                            if (u != null) uris.add(u)
                        }
                    } else if (d?.data != null) {
                        uris.add(d!!.data!!)
                    }
                }
                finishFileChooser(if (uris.isNotEmpty()) uris.toTypedArray() else null)
            }
            REQ_ENTRY_PICK -> {
                // v176: 🛂 입국사이트 안의 파일 선택 — 페이지 창이 아니라 인앱 브라우저로 돌려준다
                finishEntryFilePicker(if (resultCode == RESULT_OK) data?.data else null)
            }
            REQ_ALBUM -> {
                // v123: AI 도우미 🖼️ 앨범 — 고른 사진과 찍힌 위치를 페이지로 보낸다
                deliverAlbumPhoto(if (resultCode == RESULT_OK) data?.data else null)
            }
            REQ_YT_CAPTURE -> {
                // v232 🎧 유튜브 학습 내부 오디오 캡처 — 동의하면 mediaProjection 포그라운드 서비스 시작
                if (resultCode == RESULT_OK && data != null) {
                    // v241: 시작 실패를 원인 코드로 알리고, Android 12+ FGS 시작 제한이면 한 번 더 시도한다
                    startYtCaptureService(resultCode, data, 1)
                } else {
                    Log.i(TAG, "v232 MediaProjection 동의 취소 — 캡처 권한 거절")
                    dispatchYtAudioEvent("denied", "")
                }
            }
            else -> {
                // 나머지 요청은 여기서 할 일 없음
            }
        }
    }

    /* =====================================================================
       v179 📷 카메라가 찍은 원본을 WebView 로 넘기기 전에 가볍게
         제보(2026-12-17): "카메라로 사진 찍으면 어플이 꺼져버리는데 오류 난거야??"
           · 카메라 앱이 찍은 수천만 화소 원본(5~12MB)을 그대로 <input type="file"> 로 넘기면
             WebView 안 resizing/디코딩에서 메모리가 터져(OOM) 앱이 꺼진다.
           · 백그라운드 스레드에서 BitmapFactory.Options(inSampleSize) 로 먼저 줄여 디코딩 →
             EXIF 회전 정방향 보정 → 최대 변 1200px 이하(v188) → JPEG 85% → cacheDir/cam/shot_small_*.jpg
           · 그 가벼운 파일의 URI(FileProvider)를 finishFileChooser 로 넘긴다. 원본 임시 파일과 오래된 shot_small_* 은 정리.
           · 모두 Throwable 로 방어 — 실패해도 앱이 꺼지지 않고, 3MB 이하 원본만 대신 넘긴다. */
    private fun shrinkCameraShot(uri: Uri, origPath: String?): Uri? {
        val dir = File(cacheDir, "cam")
        if (!dir.exists()) dir.mkdirs()
        lastSmallShotPath = null
        // ① 원본 크기만 먼저 읽어 inSampleSize 결정 (메모리에 통째로 올리지 않는다)
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        try {
            openShotStream(uri, origPath)?.use { BitmapFactory.decodeStream(it, null, bounds) }
        } catch (t: Throwable) { Log.w(TAG, "사진 크기 읽기 실패: ${t.message}") }
        jbTrace("cam:축소 시작 " + bounds.outWidth + "x" + bounds.outHeight)
        if (bounds.outWidth <= 0 || bounds.outHeight <= 0) {
            jbTrace("cam:축소 실패 — 사진 크기를 못 읽음")
            return null
        }
        val maxSide = maxOf(bounds.outWidth, bounds.outHeight)
        var sample = 1
        // v188: 1600 → 1200 — 메뉴판·영수증 글씨는 그대로 읽히는데 원본 픽셀이 44% 줄어 메모리가 모자라지 않는다
        while (maxSide / (sample * 2) >= 1200) sample *= 2
        var decoded: Bitmap? = try {
            val opts = BitmapFactory.Options().apply { inSampleSize = sample }
            openShotStream(uri, origPath)?.use { BitmapFactory.decodeStream(it, null, opts) }
        } catch (t: Throwable) { Log.w(TAG, "사진 디코딩 실패: ${t.message}"); null }
        if (decoded == null) {
            // v188: OOM(OutOfMemoryError)까지 Throwable 로 잡고, 메모리를 절반만 쓰는 RGB_565 · 한 단계 더 줄인
            //   표본으로 한 번 더 시도한다 (큰 사진에서 앱이 꺼지던 자리)
            decoded = try {
                val o2 = BitmapFactory.Options().apply {
                    inSampleSize = sample * 2
                    inPreferredConfig = Bitmap.Config.RGB_565
                }
                openShotStream(uri, origPath)?.use { BitmapFactory.decodeStream(it, null, o2) }
            } catch (t: Throwable) { Log.w(TAG, "사진 디코딩(RGB_565) 실패: ${t.message}"); null }
        }
        val src: Bitmap = decoded ?: run {
            jbTrace("cam:축소 실패 — 디코딩 실패(메모리 부족 포함)")
            return null
        }
        // ② EXIF 회전 정방향 보정 ③ 최대 변 1200px 이하
        val rotated = try { applyShotExifRotation(uri, src) } catch (t: Throwable) { src }
        val bmp = try { fitShotMaxSide(rotated, 1200) } catch (t: Throwable) { rotated }
        val outW = bmp.width
        val outH = bmp.height
        val outFile = File(dir, "shot_small_${System.currentTimeMillis()}.jpg")
        var ok = false
        try {
            FileOutputStream(outFile).use { fos ->
                ok = bmp.compress(Bitmap.CompressFormat.JPEG, 85, fos)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "사진 축소 저장 실패: ${t.message}")
            ok = false
        }
        try { if (bmp !== src) src.recycle() } catch (t: Throwable) { }
        try { if (rotated !== src && rotated !== bmp) rotated.recycle() } catch (t: Throwable) { }
        try { bmp.recycle() } catch (t: Throwable) { }
        if (!ok || !outFile.exists() || outFile.length() <= 0L) {
            jbTrace("cam:축소 실패 — 저장 안 됨")
            try { outFile.delete() } catch (t: Throwable) { }
            return null
        }
        jbTrace("cam:축소 ok " + outFile.length() + "B " + outW + "x" + outH)
        // ④ 원본 임시 파일 정리 + 오래된 축소본 정리 (오류는 무시)
        try { if (!origPath.isNullOrBlank()) { val f = File(origPath); if (f.exists()) f.delete() } } catch (t: Throwable) { }
        try { contentResolver.delete(uri, null, null) } catch (t: Throwable) { }
        try {
            val old = System.currentTimeMillis() - 6L * 3600_000L
            dir.listFiles()?.forEach { f ->
                if (f.name.startsWith("shot_small_") && f.lastModified() < old) {
                    try { f.delete() } catch (t: Throwable) { }
                }
            }
        } catch (t: Throwable) { }
        lastSmallShotPath = outFile.absolutePath     // v190: 페이지가 사진을 못 받으면 이 파일을 직접 밀어 넣는다
        return try {
            FileProvider.getUriForFile(this, "$packageName.fileprovider", outFile)
        } catch (t: Throwable) {
            jbTrace("cam:FileProvider URI 만들기 실패 " + t.javaClass.simpleName + ":" + t.message)
            null
        }
    }

    /**
     * v190: 카메라가 찍은 사진을 여는 통로 — ContentResolver(FileProvider URI)가 안 열리면
     *  카메라가 적어 둔 실제 파일 경로(origPath)로 한 번 더 시도한다.
     *  (MIUI 에서 FileProvider URI 디코딩이 실패해 "사진은 찍혔는데 아무 일도 안 일어나는" 경우의 안전망)
     */
    private fun openShotStream(uri: Uri, origPath: String?): java.io.InputStream? {
        try {
            val ins = contentResolver.openInputStream(uri)
            if (ins != null) return ins
            jbTrace("cam:ContentResolver 가 빈 통로 — 파일 경로로 대체")
        } catch (t: Throwable) {
            jbTrace("cam:ContentResolver 열기 실패 " + t.javaClass.simpleName + ":" + t.message)
        }
        try {
            if (!origPath.isNullOrBlank()) {
                val f = File(origPath)
                if (f.exists() && f.length() > 0L) {
                    jbTrace("cam:파일 경로로 대체 열기 " + f.length() + "B")
                    return java.io.FileInputStream(f)
                }
                jbTrace("cam:파일 경로도 비어 있음")
            }
        } catch (t: Throwable) {
            jbTrace("cam:파일 경로 열기 실패 " + t.javaClass.simpleName + ":" + t.message)
        }
        return null
    }

    /** EXIF 방향(90/180/270)만큼 돌려 바로 세운다 — 회전이 없으면 원본 그대로 */
    private fun applyShotExifRotation(uri: Uri, bmp: Bitmap): Bitmap {
        var deg = 0
        try {
            contentResolver.openInputStream(uri)?.use { ins ->
                val exif = ExifInterface(ins)
                deg = when (exif.getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL)) {
                    ExifInterface.ORIENTATION_ROTATE_90 -> 90
                    ExifInterface.ORIENTATION_ROTATE_180 -> 180
                    ExifInterface.ORIENTATION_ROTATE_270 -> 270
                    else -> 0
                }
            }
        } catch (t: Throwable) { }
        if (deg == 0) return bmp
        return try {
            val m = android.graphics.Matrix().apply { postRotate(deg.toFloat()) }
            Bitmap.createBitmap(bmp, 0, 0, bmp.width, bmp.height, m, true)
        } catch (t: Throwable) { bmp }
    }

    /** 최대 변이 maxSide 를 넘으면 비율을 유지해 그 이하로 줄인다 */
    private fun fitShotMaxSide(bmp: Bitmap, maxSide: Int): Bitmap {
        val w = bmp.width
        val h = bmp.height
        val big = maxOf(w, h)
        if (big <= maxSide || big <= 0) return bmp
        val scale = maxSide.toFloat() / big.toFloat()
        val nw = maxOf(1, Math.round(w * scale))
        val nh = maxOf(1, Math.round(h * scale))
        return try { Bitmap.createScaledBitmap(bmp, nw, nh, true) } catch (t: Throwable) { bmp }
    }

    // =====================================================================
    //  v123: 앨범(갤러리)에서 고른 사진 + 사진에 찍힌 GPS(EXIF)
    // =====================================================================

    /**
     * 앨범 앱을 연다. ACTION_PICK(최근 사진이 바로 보임) → ACTION_OPEN_DOCUMENT 순서.
     *  열지 못하면 false — 페이지는 위치 없이 사진만으로도 설명을 계속한다.
     */
    private fun startAlbumPick(): Boolean {
        /* v372: Android 13+ 는 한 장 고르기도 Photo Picker(ACTION_PICK_IMAGES) 우선 → ACTION_PICK → ACTION_OPEN_DOCUMENT 폴백 */
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            try {
                val pick = Intent(MediaStore.ACTION_PICK_IMAGES).apply { type = "image/*" }
                startActivityForResult(pick, REQ_ALBUM)
                Log.i(TAG, "v372 앨범 Photo Picker 열기 (ACTION_PICK_IMAGES)")
                return true
            } catch (e: Exception) {
                Log.w(TAG, "v372 앨범 Photo Picker 실패 → ACTION_PICK: ${e.message}")
            }
        }
        val intent = Intent(Intent.ACTION_PICK, MediaStore.Images.Media.EXTERNAL_CONTENT_URI)
        try {
            startActivityForResult(intent, REQ_ALBUM)
            return true
        } catch (e: Exception) {
            Log.w(TAG, "ACTION_PICK 앨범 열기 실패: ${e.message}")
        }
        return try {
            val doc = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                addCategory(Intent.CATEGORY_OPENABLE)
                type = "image/*"
            }
            startActivityForResult(doc, REQ_ALBUM)
            true
        } catch (e: Exception) {
            Log.w(TAG, "문서 선택기 열기 실패: ${e.message}")
            false
        }
    }

    /** 고른 사진 → 'album' 이벤트 {ok, dataUrl, lat, lon}. 읽지 못하면 ok=false 만 보낸다. */
    private fun deliverAlbumPhoto(uri: Uri?) {
        if (uri == null) {
            emit("album", "ok" to false)
            return
        }
        // 사진 읽기·축소는 무거우니 화면 스레드 밖에서 (emit 이 알아서 화면으로 돌려 준다)
        Thread {
            try {
                val dataUrl = albumDataUrl(uri)
                if (dataUrl.isEmpty()) {
                    emit("album", "ok" to false)
                    return@Thread
                }
                val gps = albumGps(uri)             // 없으면 (null, null) — emit 이 빼고 보낸다
                // v124: 사진 좌표 → 지명(역지오코딩). 못 찾으면 좌표만 보낸다 (설명은 그대로 계속)
                val nm = if (gps.first != null && gps.second != null) albumPlaceName(gps.first!!, gps.second!!) else null
                emit("album", "ok" to true, "dataUrl" to dataUrl, "lat" to gps.first, "lon" to gps.second,
                    "place" to nm?.first, "admin" to nm?.second, "country" to nm?.third)
            } catch (t: Throwable) {
                Log.w(TAG, "앨범 사진 읽기 실패: ${t.message}")
                emit("album", "ok" to false)
            }
        }.start()
    }

    /**
     *  사진에 적힌 GPS 위치 — ① EXIF(도·분·초) → ② MediaStore(LATITUDE·LONGITUDE) 순서.
     *  권한·형식 문제는 조용히 넘기고 (null, null) 을 돌려 준다.
     */
    private fun albumGps(uri: Uri): Pair<Double?, Double?> {
        try {
            contentResolver.openInputStream(uri)?.use { ins ->
                val exif = ExifInterface(ins)
                val latRaw = exif.getAttribute(ExifInterface.TAG_GPS_LATITUDE)
                val lonRaw = exif.getAttribute(ExifInterface.TAG_GPS_LONGITUDE)
                if (!latRaw.isNullOrBlank() && !lonRaw.isNullOrBlank()) {
                    val latN = dmsToDegrees(latRaw)
                    val lonN = dmsToDegrees(lonRaw)
                    if (latN != null && lonN != null) {
                        val sRef = exif.getAttribute(ExifInterface.TAG_GPS_LATITUDE_REF)
                        val wRef = exif.getAttribute(ExifInterface.TAG_GPS_LONGITUDE_REF)
                        val lat = if (sRef?.uppercase(Locale.ROOT) == "S") -latN else latN
                        val lon = if (wRef?.uppercase(Locale.ROOT) == "W") -lonN else lonN
                        if (validGps(lat, lon)) return Pair(lat, lon)
                    }
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "EXIF GPS 읽기 실패: ${t.message}")
        }
        try {
            contentResolver.query(
                uri,
                arrayOf(MediaStore.Images.Media.LATITUDE, MediaStore.Images.Media.LONGITUDE),
                null, null, null
            )?.use { c ->
                if (c.moveToFirst()) {
                    val lat = if (c.isNull(0)) null else c.getDouble(0)
                    val lon = if (c.isNull(1)) null else c.getDouble(1)
                    if (lat != null && lon != null && validGps(lat, lon)) return Pair(lat, lon)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "MediaStore 위치 읽기 실패: ${t.message}")
        }
        return Pair(null, null)
    }

    /** 0,0 이거나 범위를 벗어난 좌표는 '위치 없음'으로 본다 (위치를 안 켠 폰이 0,0 을 넣는 경우) */
    private fun validGps(lat: Double, lon: Double): Boolean {
        if (lat.isNaN() || lon.isNaN()) return false
        if (kotlin.math.abs(lat) > 90.0 || kotlin.math.abs(lon) > 180.0) return false
        return !(lat == 0.0 && lon == 0.0)
    }

    // =====================================================================
    //  v124: 사진 좌표 → 지명 (역지오코딩)
    // =====================================================================

    /**
     *  사진에 찍힌 좌표를 사람이 읽는 지명으로 바꿔 돌려준다 — Triple(place, admin, country).
     *  place 예: "경상남도 창원시" · "제주특별자치도 서귀포시" · "태국 촌부리(Bang Phra)" · "태국 파타야"
     *  기기 안 Geocoder 를 쓰므로(구글 백엔드) 인터넷이 없거나 못 찾으면 null — 페이지는 좌표만으로 설명을 계속한다.
     */
    private fun albumPlaceName(lat: Double, lon: Double): Triple<String, String, String>? {
        val addr = geocode(lat, lon) ?: return null
        val country = addr.countryName?.trim().orEmpty()
        val admin = addr.adminArea?.trim().orEmpty()               // 시·도 (경상남도)
        val city = (addr.locality ?: addr.subAdminArea)?.trim().orEmpty()   // 시·군·구 (창원시)
        val district = addr.subLocality?.trim().orEmpty()            // 동·읍·면 (Bang Phra)
        val isKorea = addr.countryCode.equals("KR", true) ||
            country.contains("한국") || country.contains("대한민국") ||
            country.contains("Korea", true)
        val room = ArrayList<String>()
        if (isKorea) {
            if (admin.isNotEmpty()) room.add(admin)
            if (city.isNotEmpty() && city != admin) room.add(city)
            if (room.isEmpty() && district.isNotEmpty()) room.add(district)
        } else {
            val head = country.ifEmpty { admin }
            if (head.isNotEmpty()) room.add(head)
            if (city.isNotEmpty() && city != head) room.add(city)
            if (room.isEmpty() && district.isNotEmpty()) room.add(district)
        }
        if (room.isEmpty()) return null
        var place = room.joinToString(" ")
        if (!isKorea && district.isNotEmpty() && district != city && !place.contains(district)) {
            place = "$place($district)"                 // 태국 촌부리(Bang Phra) 처럼
        }
        if (place.isBlank()) return null
        return Triple(place, admin.ifEmpty { city }, country)
    }

    /**
     *  Geocoder 한 번 — API 33 부터는 비동기 오버로드를 2.5초까지 기다리고,
     *  그 전에는 화면 스레드 밖(우리는 Thread)에서 부르는 동기 호출을 쓴다. 실패는 조용히 null.
     */
    @Suppress("DEPRECATION")
    private fun geocode(lat: Double, lon: Double): Address? {
        val locales = listOf(Locale.getDefault(), Locale.ENGLISH).distinctBy { it.language }
        for (loc in locales) {
            val got = try { geocodeOnce(lat, lon, loc) } catch (t: Throwable) {
                Log.w(TAG, "역지오코딩 실패: ${t.message}")
                null
            }
            if (got != null) return got
        }
        return null
    }

    @Suppress("DEPRECATION")
    private fun geocodeOnce(lat: Double, lon: Double, locale: Locale): Address? {
        val geocoder = Geocoder(this, locale)
        if (!Geocoder.isPresent()) return null
        if (Build.VERSION.SDK_INT >= 33) {
            val box = arrayOfNulls<Address>(1)
            val latch = java.util.concurrent.CountDownLatch(1)
            geocoder.getFromLocation(lat, lon, 1) { list ->
                if (!list.isNullOrEmpty()) box[0] = list[0]
                latch.countDown()
            }
            latch.await(2500, java.util.concurrent.TimeUnit.MILLISECONDS)
            return box[0]
        }
        val list = geocoder.getFromLocation(lat, lon, 1)
        return if (list.isNullOrEmpty()) null else list[0]
    }

    /** EXIF 의 "35/1,52/1,1234/100" (도,분,초) → 35.8714… */
    private fun dmsToDegrees(raw: String): Double? {
        val parts = raw.split(',')
        if (parts.isEmpty()) return null
        fun rational(s: String): Double {
            val t = s.trim()
            val slash = t.indexOf('/')
            if (slash < 0) return t.toDoubleOrNull() ?: 0.0
            val a = t.substring(0, slash).toDoubleOrNull() ?: 0.0
            val b = t.substring(slash + 1).toDoubleOrNull() ?: 1.0
            return if (b == 0.0) 0.0 else a / b
        }
        var out = 0.0
        for ((i, p) in parts.withIndex()) {
            if (i > 2) break
            out += rational(p) / Math.pow(60.0, i.toDouble())
        }
        return if (out.isFinite()) out else null
    }

    /** 고른 사진을 AI 에 보내기 좋은 크기(≤1024px, JPEG 84%)로 줄여 data URL 로 만든다. */
    private fun albumDataUrl(uri: Uri): String {
        val bytes = try {
            contentResolver.openInputStream(uri)?.use { it.readBytes() } ?: return ""
        } catch (t: Throwable) {
            Log.w(TAG, "앨범 사진 읽기 실패: ${t.message}")
            return ""
        }
        val bmp = albumBitmap(bytes) ?: return ""
        var w = bmp.width
        var h = bmp.height
        val maxSide = 1024
        if (w > maxSide || h > maxSide) {
            if (w >= h) {
                h = Math.round(h * maxSide.toFloat() / w)
                w = maxSide
            } else {
                w = Math.round(w * maxSide.toFloat() / h)
                h = maxSide
            }
        }
        val scaled = if (w != bmp.width || h != bmp.height) Bitmap.createScaledBitmap(bmp, w, h, true) else bmp
        return try {
            val bos = java.io.ByteArrayOutputStream()
            scaled.compress(Bitmap.CompressFormat.JPEG, 84, bos)
            "data:image/jpeg;base64," + Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP)
        } catch (t: Throwable) {
            Log.w(TAG, "앨범 사진 변환 실패: ${t.message}")
            ""
        } finally {
            if (scaled !== bmp) scaled.recycle()
            bmp.recycle()
        }
    }

    /** 사진 파일 → Bitmap (긴 변이 1024px 아래로 들어오게 inSampleSize 로 먼저 줄인다) */
    private fun albumBitmap(bytes: ByteArray): Bitmap? = try {
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
        var sample = 1
        while (bounds.outWidth > 0 && bounds.outHeight > 0 &&
            bounds.outWidth / (sample * 2) >= 1024 && bounds.outHeight / (sample * 2) >= 1024
        ) {
            sample *= 2
        }
        BitmapFactory.decodeByteArray(
            bytes, 0, bytes.size,
            BitmapFactory.Options().apply { inSampleSize = sample }
        )
    } catch (t: Throwable) {
        Log.w(TAG, "앨범 사진 디코딩 실패: ${t.message}")
        null
    }

    // =====================================================================
    //  블루투스 상태 (페이지의 ÿ 아이콘 색을 폰 상태와 맞춘다)
    // =====================================================================

    private var btReceiver: android.content.BroadcastReceiver? = null

    /** 폰의 블루투스가 실제로 켜져 있는지. 권한이 없거나 못 읽으면 false. */
    private fun bluetoothEnabled(): Boolean {
        return try {
            val mgr = getSystemService(Context.BLUETOOTH_SERVICE) as? android.bluetooth.BluetoothManager
            mgr?.adapter?.isEnabled == true
        } catch (t: Throwable) {
            Log.w(TAG, "블루투스 상태 확인 실패: ${t.message}")
            false
        }
    }

    /** v318 🎧 지금 오디오 출력 경로 분류 — 자동모드 L/R 스테레오 패닝 가드 */
    /** v320: A2DP/WIRED/BLE 실제 출력을 SCO 통신 장치보다 먼저 판정 — Android 13 BT 이어폰에서
     *   routeClassNow 가 SCO 를 반환해 L/R 스테레오·차례 띵이 통째로 꺼지던 문제 수정 (출력 목록 기준) */
    private fun routeClassNow(): String {
        return try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return "SPEAKER"
            val outs = am.getDevices(AudioManager.GET_DEVICES_OUTPUTS)
            if (outs.any { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP }) return "A2DP"
            if (outs.any { it.type == AudioDeviceInfo.TYPE_WIRED_HEADSET || it.type == AudioDeviceInfo.TYPE_WIRED_HEADPHONES || it.type == AudioDeviceInfo.TYPE_USB_HEADSET }) return "WIRED"
            if (Build.VERSION.SDK_INT >= 31 && outs.any { it.type == AudioDeviceInfo.TYPE_BLE_HEADSET || it.type == AudioDeviceInfo.TYPE_BLE_SPEAKER }) return "BLE"
            if (isBluetoothCommOpen(am)) return "SCO"
            "SPEAKER"
        } catch (t: Throwable) { "SPEAKER" }
    }

    /** v338 🎧 지금 이어폰(출력)이 연결돼 있는지 — routeClassNow 와 같은 기준 (A2DP · 유선 · USB · BLE · SCO) */
    private fun isEarbudConnectedNow(): Boolean {
        return try {
            routeClassNow() != "SPEAKER"
        } catch (t: Throwable) { false }
    }

    /** v318 🎧 이어폰 연결/해제 즉시 감지 — AudioDeviceCallback 으로 audioRoute 이벤트를 페이지에 보낸다 */
    private fun registerAudioRouteCallback() {
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
            if (audioDevCb != null) return
            val cb = object : android.media.AudioDeviceCallback() {
                override fun onAudioDevicesAdded(addedDevices: Array<out AudioDeviceInfo>?) { emitAudioRoute(); autoScoGuardSoon("device+") }
                override fun onAudioDevicesRemoved(removedDevices: Array<out AudioDeviceInfo>?) { emitAudioRoute(); autoScoGuardSoon("device-") }
            }
            am.registerAudioDeviceCallback(cb, Handler(Looper.getMainLooper()))
            audioDevCb = cb
        } catch (t: Throwable) {
            Log.w(TAG, "v318 AudioDeviceCallback 등록 실패: ${t.message}")
        }
    }

    private fun unregisterAudioRouteCallback() {
        val cb = audioDevCb ?: return
        audioDevCb = null
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            am?.unregisterAudioDeviceCallback(cb)
        } catch (t: Throwable) { }
    }

    private fun emitAudioRoute() {
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            try { amObserve(am, "route") } catch (t: Throwable) { }
            val outs = try { am?.getDevices(AudioManager.GET_DEVICES_OUTPUTS) ?: emptyArray() } catch (t: Throwable) { emptyArray() }
            val a2dp = outs.any { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP }
            val wired = outs.any { it.type == AudioDeviceInfo.TYPE_WIRED_HEADSET || it.type == AudioDeviceInfo.TYPE_WIRED_HEADPHONES || it.type == AudioDeviceInfo.TYPE_USB_HEADSET }
            val ble = Build.VERSION.SDK_INT >= 31 && outs.any { it.type == AudioDeviceInfo.TYPE_BLE_HEADSET || it.type == AudioDeviceInfo.TYPE_BLE_SPEAKER }
            val sco = am != null && isBluetoothCommOpen(am)
            emit("audioRoute", "route" to routeClassNow(), "a2dp" to a2dp, "wired" to wired, "ble" to ble, "sco" to sco, "bt" to bluetoothEnabled())
        } catch (t: Throwable) { }
    }

    /** v318 🎧 자동모드 이어폰 버튼 1번 — Activity MediaSession (핸즈프리 FGS 세션과 별개 · 자동모드일 때만 활성) */
    private fun startAutoMediaSession() {
        try {
            if (autoMediaSession != null) return
            val ms = android.media.session.MediaSession(this, "JuneBeeAutoEar")
            ms.setCallback(object : android.media.session.MediaSession.Callback() {
                override fun onMediaButtonEvent(mediaButtonIntent: Intent): Boolean {
                    val ev = try {
                        if (Build.VERSION.SDK_INT >= 33) mediaButtonIntent.getParcelableExtra(Intent.EXTRA_KEY_EVENT, android.view.KeyEvent::class.java)
                        else {
                            @Suppress("DEPRECATION")
                            mediaButtonIntent.getParcelableExtra(Intent.EXTRA_KEY_EVENT)
                        }
                    } catch (t: Throwable) { null }
                    val code = ev?.keyCode ?: 0
                    /* v330 🔎 onMediaButtonEvent 수신 횟수·마지막 keyCode 기록 */
                    try { if (ev != null) { earKeyEvN++; earKeyEvCode = code } } catch (t: Throwable) { }
                    if (ev != null && isEarOneTouchKey(code)) {
                        if (ev.action == android.view.KeyEvent.ACTION_DOWN && ev.repeatCount == 0) dispatchEarphoneOneTouch(code)
                        return true
                    }
                    return super.onMediaButtonEvent(mediaButtonIntent)
                }
                override fun onPlay() { dispatchEarphoneOneTouch(android.view.KeyEvent.KEYCODE_MEDIA_PLAY) }
                override fun onPause() { dispatchEarphoneOneTouch(android.view.KeyEvent.KEYCODE_MEDIA_PAUSE) }
                override fun onSkipToNext() { dispatchEarphoneOneTouch(android.view.KeyEvent.KEYCODE_MEDIA_NEXT) }
                override fun onSkipToPrevious() { dispatchEarphoneOneTouch(android.view.KeyEvent.KEYCODE_MEDIA_PREVIOUS) }
                override fun onStop() { dispatchEarphoneOneTouch(android.view.KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE) }
                /* v332 👆 이어폰 양쪽 터치 보강 — 되감기·빨리감기(양쪽 터치·길게)도 한 번 터치로 받는다 */
                override fun onRewind() { dispatchEarphoneOneTouch(android.view.KeyEvent.KEYCODE_MEDIA_REWIND) }
                override fun onFastForward() { dispatchEarphoneOneTouch(android.view.KeyEvent.KEYCODE_MEDIA_FAST_FORWARD) }
            }, Handler(Looper.getMainLooper()))
            val actions = android.media.session.PlaybackState.ACTION_PLAY_PAUSE or android.media.session.PlaybackState.ACTION_PLAY or
                android.media.session.PlaybackState.ACTION_PAUSE or android.media.session.PlaybackState.ACTION_SKIP_TO_NEXT or
                android.media.session.PlaybackState.ACTION_SKIP_TO_PREVIOUS or android.media.session.PlaybackState.ACTION_STOP or
                android.media.session.PlaybackState.ACTION_REWIND or android.media.session.PlaybackState.ACTION_FAST_FORWARD
            val state = android.media.session.PlaybackState.Builder()
                .setActions(actions)
                .setState(android.media.session.PlaybackState.STATE_PLAYING, android.media.session.PlaybackState.PLAYBACK_POSITION_UNKNOWN, 1f)
                .build()
            ms.setPlaybackState(state)
            try {
                ms.setFlags(android.media.session.MediaSession.FLAG_HANDLES_MEDIA_BUTTONS or android.media.session.MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS)
            } catch (e0: Exception) { }
            /* v330: 로컬 미디어 세션으로 표시(USAGE_MEDIA · CONTENT_TYPE_SPEECH) — 이어폰 버튼 라우팅을 이 세션 우선으로 */
            try { ms.setPlaybackToLocal(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()) } catch (e1: Exception) { }
            ms.isActive = true
            autoMediaSession = ms
            /* v330 🎧 오디오 포커스(AUDIOFOCUS_GAIN) — 배경 음악 앱을 멈춰 이어폰 버튼(미디어 버튼)이 우리 세션으로 오게 한다
               · 주머니 모드(핸즈프리 SCO)·AI 음성 포커스(kind 2)와 섞이지 않게 kind 3 으로 표시하고 stopAutoMediaSession 에서만 반납 */
            try { if (!earphoneMode && !btKeepSession) requestAudioFocus(3) } catch (t: Throwable) { }
            Log.i(TAG, "v318 자동모드 MediaSession 활성 — 이어폰 버튼 1번 대기/재개·차례 바꾸기")
        } catch (t: Throwable) {
            Log.w(TAG, "v318 자동모드 MediaSession 시작 실패: ${t.message}")
        }
    }

    private fun stopAutoMediaSession() {
        /* v330: kind 3(자동+이어폰 MediaSession) 포커스만 반납 — 주머니 모드(kind 2) 포커스는 건드리지 않는다 */
        try { abandonAudioFocus(kindOnly = 3) } catch (t: Throwable) { }
        val ms = autoMediaSession ?: return
        autoMediaSession = null
        try { ms.isActive = false } catch (e0: Exception) { }
        try { ms.setCallback(null) } catch (e1: Exception) { }
        try { ms.release() } catch (e2: Exception) { }
        Log.i(TAG, "v318 자동모드 MediaSession 해제")
    }

    private fun isEarOneTouchKey(code: Int): Boolean {
        return code == android.view.KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE || code == android.view.KeyEvent.KEYCODE_MEDIA_PLAY ||
            code == android.view.KeyEvent.KEYCODE_MEDIA_PAUSE || code == android.view.KeyEvent.KEYCODE_HEADSETHOOK ||
            code == android.view.KeyEvent.KEYCODE_MEDIA_NEXT || code == android.view.KeyEvent.KEYCODE_MEDIA_PREVIOUS ||
            /* v332 👆 되감기(89)·빨리감기(90) — 이어폰 양쪽 터치·길게 누르기 신호 */
            code == android.view.KeyEvent.KEYCODE_MEDIA_REWIND || code == android.view.KeyEvent.KEYCODE_MEDIA_FAST_FORWARD
    }

    /** 페이지에 지금 블루투스 상태를 알려 준다 → window.__onBtState(true/false) */
    private fun emitBtState() {
        val on = bluetoothEnabled()
        try {
            webView.post {
                try {
                    webView.evaluateJavascript("window.__onBtState && window.__onBtState($on)", null)
                } catch (e: Exception) {
                    // 무시
                }
            }
        } catch (e: Exception) {
            // 무시
        }
    }

    private fun registerBtReceiver() {
        if (btReceiver != null) return
        val filter = android.content.IntentFilter(android.bluetooth.BluetoothAdapter.ACTION_STATE_CHANGED)
        val r = object : android.content.BroadcastReceiver() {
            override fun onReceive(c: Context?, intent: android.content.Intent?) {
                if (intent?.action != android.bluetooth.BluetoothAdapter.ACTION_STATE_CHANGED) return
                /* v250 🎧 블루투스 껐다 켜기 — 예전에는 아이콘(JS __onBtState)만 갱신해서,
                   btSessionActive · WhisperSpeech.bluetoothMic · scoBlockedUntil · MODE_IN_COMMUNICATION ·
                   DeepgramSpeech.earphoneBtMic 같은 SCO 상태가 그대로 남아 이어폰 모드·폰 마이크가
                   앱을 다시 켤 때까지 막혔다. 상태가 바뀌면 네이티브 상태를 먼저 초기화하고 화면에 알린다 */
                val st = try {
                    intent.getIntExtra(android.bluetooth.BluetoothAdapter.EXTRA_STATE, -1)
                } catch (t: Throwable) { -1 }
                when (st) {
                    android.bluetooth.BluetoothAdapter.STATE_TURNING_OFF,
                    android.bluetooth.BluetoothAdapter.STATE_OFF -> {
                        resetBluetoothAudioState("off", false)
                        emit("btState", "on" to false)
                    }
                    android.bluetooth.BluetoothAdapter.STATE_ON -> {
                        resetBluetoothAudioState("on", true)
                        emit("btState", "on" to true)
                    }
                }
                emitBtState()
            }
        }
        try {
            if (Build.VERSION.SDK_INT >= 33) {
                registerReceiver(r, filter, Context.RECEIVER_NOT_EXPORTED)
            } else {
                registerReceiver(r, filter)
            }
            btReceiver = r
        } catch (t: Throwable) {
            Log.w(TAG, "블루투스 리시버 등록 실패: ${t.message}")
        }
    }

    private fun unregisterBtReceiver() {
        val r = btReceiver ?: return
        try {
            unregisterReceiver(r)
        } catch (e: Exception) {
            // 무시
        }
        btReceiver = null
    }

    /**
     * v250 🎧 블루투스 껐다 켜기 · 이어폰 연결 해제 · 토글 OFF — 이어폰(SCO) 라우팅에 남아 있는 상태를 모두 초기화한다.
     *   · btSessionActive / WhisperSpeech.bluetoothMic / btColdStart / scoBlockedUntil(2분 폴백 타이머)
     *   · DeepgramSpeech.earphoneBtMic 플래그
     *   · AudioManager 통신 장치(clearCommunicationDevice) · stopBluetoothSco · MODE_NORMAL
     *   · 통화 오인으로 걸린 earphonePausedByCall (실제 통화면 500ms 통화 감시가 곧바로 다시 잡는다)
     *   · 화면에는 micSource none 을 보내고, 리시버가 이어서 btState(on/off) 를 보낸다 (JS 가 이어폰 루프를 다시 민다)
     */
    private fun resetBluetoothAudioState(reason: String, btOn: Boolean) {
        try {
            scoBlockedUntil = 0L
            btColdStart = false
            WhisperSpeech.bluetoothMic = false
            btSessionActive = false
            try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            if (am != null) {
                amTrack("resetBtAudio", "devClr")
                try {
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) am.clearCommunicationDevice()
                } catch (t: Throwable) { }
                amTrack("resetBtAudio", "scoOff")
                try {
                    @Suppress("DEPRECATION")
                    am.stopBluetoothSco()
                } catch (t: Throwable) { }
                try {
                    @Suppress("DEPRECATION")
                    am.isBluetoothScoOn = false
                } catch (t: Throwable) { }
                amTrack("resetBtAudio", "m0")
                try { am.mode = AudioManager.MODE_NORMAL } catch (t: Throwable) { }
            }
            earphonePausedByCall = false
            earCallStableSince = 0L
            try { emit("micSource", "src" to "none") } catch (t: Throwable) { }
            Log.i(TAG, "v250 BT $reason → state reset (btOn=$btOn) btSessionActive=false bluetoothMic=false scoBlockedUntil=0 mode=NORMAL")
        } catch (t: Throwable) {
            Log.w(TAG, "v250 BT state reset 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  페이지 → 앱 호출 (window.AndroidBridge)
    // =====================================================================

    /* ==== v152: 브라우저 CORS 를 타지 않는 네이티브 HTTP POST ====
       준 요청(2026-12-16): "사진·앨범·라이브·메뉴가 자꾸 Failed to fetch 로 실패해"
         · 중계 워커(AI_PROXY_URL)나 외부 API 가 502 를 내면 CORS 헤더가 없어
           WebView 의 fetch() 가 TypeError: Failed to fetch 로 죽었다
         · JsBridge.postJson 이 HttpURLConnection 으로 대신 POST 하고 실제 HTTP status + 본문을
           {"ok":true,"status":200,"body":"..."} 로 돌려준다 (CORS 문제 0%) */
    private fun postErrJson(code: String): String = try {
        JSONObject().put("ok", false).put("status", 0).put("body", code).toString()
    } catch (t: Throwable) {
        "{\"ok\":false,\"status\":0,\"body\":\"err\"}"
    }

    private fun httpPostJson(url: String, headers: Map<String, String>, body: String): String {
        var conn: HttpURLConnection? = null
        return try {
            conn = (URL(url).openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 25000          // 25초 — 페이지 재시도(3번)까지 넉넉히
                readTimeout = 25000
                instanceFollowRedirects = true
                doInput = true
                doOutput = true
                setRequestProperty("Accept", "application/json")
                for ((k, v) in headers) setRequestProperty(k, v)
            }
            val bytes = body.toByteArray(Charsets.UTF_8)
            conn.setFixedLengthStreamingMode(bytes.size)
            conn.outputStream.use { it.write(bytes) }
            val status = conn.responseCode
            val stream = if (status in 200..299) conn.inputStream else (conn.errorStream ?: conn.inputStream)
            val text = try {
                stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: ""
            } catch (t: Throwable) {
                ""
            }
            val o = JSONObject()
            o.put("ok", status in 200..299)
            o.put("status", status)
            o.put("body", text)
            o.toString()
        } catch (t: Throwable) {
            Log.w(TAG, "postJson 실패: $url ${t.message}")
            postErrJson("fail:" + (t.message ?: "err"))
        } finally {
            try { conn?.disconnect() } catch (t: Throwable) { }
        }
    }

    // =====================================================================
    //  v202 🔒 여권 · 신분증 잠금 — 폰 지문·얼굴·기기 비밀번호
    //    준 요청(2026-12-18): "여권·신분증을 열 때만 잠금 인증 · 앱은 지문/얼굴/기기 비밀번호"
    //    · 페이지: window.AndroidNative.passportUnlock() → 결과는 window.jbPassUnlockResult('ok'|'fail'|'nocred')
    //    · 안드로이드 10(29) 이상 = BiometricPrompt(BIOMETRIC_WEAK | DEVICE_CREDENTIAL)
    //      그 아래 = KeyguardManager 확인 창 (지문을 못 쓰면 기기 비밀번호로)
    // =====================================================================
    private var passAuthRunning = false

    /** 페이지가 부른다 — 잠금 창을 띄우고 결과를 자바스크립트로 돌려준다 */
    private fun passportUnlockStart() {
        if (passAuthRunning) return
        passAuthRunning = true
        try {
            if (android.os.Build.VERSION.SDK_INT >= 29) {
                val builder = android.hardware.biometrics.BiometricPrompt.Builder(this)
                    .setTitle("🔒 여권 · 신분증")
                    .setSubtitle("지문 · 얼굴 · 기기 비밀번호로 열어 주세요")
                try {
                    builder.setAllowedAuthenticators(
                        android.hardware.biometrics.BiometricManager.Authenticators.BIOMETRIC_WEAK or
                            android.hardware.biometrics.BiometricManager.Authenticators.DEVICE_CREDENTIAL
                    )
                } catch (t: Throwable) {
                    try { builder.setDeviceCredentialAllowed(true) } catch (t2: Throwable) { }
                }
                val prompt = builder.build()
                prompt.authenticate(
                    android.os.CancellationSignal(),
                    mainExecutor,
                    object : android.hardware.biometrics.BiometricPrompt.AuthenticationCallback() {
                        override fun onAuthenticationSucceeded(result: android.hardware.biometrics.BiometricPrompt.AuthenticationResult?) {
                            passAuthRunning = false
                            postPassUnlockResult("ok")
                        }
                        override fun onAuthenticationError(errorCode: Int, errString: CharSequence?) {
                            passAuthRunning = false
                            // 12 = 어떤 인증도 등록돼 있지 않음 / 11 = 등록된 게 없음
                            val noCred = errorCode == android.hardware.biometrics.BiometricPrompt.BIOMETRIC_ERROR_NO_BIOMETRICS ||
                                errorCode == android.hardware.biometrics.BiometricPrompt.BIOMETRIC_ERROR_HW_NOT_PRESENT
                            postPassUnlockResult(if (noCred) "nocred" else "fail")
                        }
                    }
                )
                return
            }
        } catch (t: Throwable) {
            Log.w(TAG, "지문 창을 열지 못했어요: ${t.message}")
        }
        // 지문 API 가 없거나 창을 못 열면 — 기기 화면 잠금(비밀번호·패턴) 창
        passAuthRunning = false
        try {
            val km = getSystemService(Context.KEYGUARD_SERVICE) as android.app.KeyguardManager
            if (km.isKeyguardSecure) {
                val i = km.createConfirmDeviceCredentialIntent("🔒 여권 · 신분증", "기기 비밀번호를 넣어 주세요")
                if (i != null) { startActivityForResult(i, REQ_PASS_UNLOCK); return }
            }
            postPassUnlockResult("nocred")
        } catch (t: Throwable) {
            postPassUnlockResult("fail")
        }
    }

    /** 결과를 페이지로 — window.jbPassUnlockResult('ok'|'fail'|'nocred') */
    private fun postPassUnlockResult(r: String) {
        ui.post {
            try {
                webView.evaluateJavascript(
                    "window.jbPassUnlockResult&&window.jbPassUnlockResult(" +
                        org.json.JSONObject.quote(r) + ")", null
                )
            } catch (t: Throwable) {
                Log.w(TAG, "잠금 결과 전달 실패: ${t.message}")
            }
        }
    }

    inner class JsBridge {

        /**
         * v202 ✈️ 항공권 목록을 네이티브에 넘긴다 — 출발 당일 지연·결항·게이트 변경 알림(FlightAlertWorker)
         *   · 페이지: window.AndroidNative.setFlightAlerts(JSON.stringify([{flight:'KE651', date:'2027-03-02'}, …]), mode)
         *   · 빈 목록이면 예약을 취소한다 (등록된 항공권 없음)
         */
        @JavascriptInterface
        fun setFlightAlerts(json: String?, mode: String?): String {
            return try {
                FlightAlertWorker.sync(this@MainActivity, json ?: "[]", mode ?: "out")
                "ok"
            } catch (t: Throwable) {
                Log.w(TAG, "항공권 알림 동기화 실패: ${t.message}")
                "err"
            }
        }

        /**
         * v360 🔔 항공권 가격 알림 목록을 네이티브에 넘긴다 (FlightPriceAlertWorker · 6시간 주기)
         *   · 페이지: window.AndroidBridge.setFlightPriceAlerts(JSON.stringify([{origin, destination, target, …}, …]))
         *   · 빈 목록이면 예약을 취소한다 (켜 둔 가격 알림 없음)
         */
        @JavascriptInterface
        fun setFlightPriceAlerts(json: String?): String {
            return try {
                FlightPriceAlertWorker.sync(this@MainActivity, json ?: "[]")
                "ok"
            } catch (t: Throwable) {
                Log.w(TAG, "항공권 가격 알림 동기화 실패: ${t.message}")
                "err"
            }
        }

        /** v360 🔔 켜 둔 가격 알림 목록 (설정 화면 목록 표시용) */
        @JavascriptInterface
        fun getFlightPriceAlerts(): String {
            return try {
                FlightPriceAlertWorker.load(this@MainActivity)
            } catch (t: Throwable) {
                "[]"
            }
        }

        /** v202 🔒 여권·신분증 잠금 — 지문·얼굴·기기 비밀번호 창을 띄운다 (결과는 jbPassUnlockResult) */
        @JavascriptInterface
        fun passportUnlock(): String {
            ui.post { try { passportUnlockStart() } catch (t: Throwable) { postPassUnlockResult("fail") } }
            return "asked"
        }

        @JavascriptInterface
        fun ping(): String = "ok"

        /** v435 ✈️ 170번: 공항 도착 택시 도우미 ON/OFF 를 네이티브 지오펜스에 조용히 반영 (앱 시작 · 토글 끔 — 권한 창 없음) */
        @JavascriptInterface
        fun setAirportGeofenceEnabled(on: Boolean): Boolean {
            return try { this@MainActivity.setAirportGeofenceEnabledFromWeb(on) } catch (t: Throwable) { false }
        }

        /** v435 ✈️ 170번: 사용자가 설정에서 이 기능을 켰을 때 — 필요하면 7개 국어 안내 뒤 위치 권한을 묻는다 */
        @JavascriptInterface
        fun enableAirportGeofenceWithPrompt(): Boolean {
            return try { this@MainActivity.enableAirportGeofenceFromWeb() } catch (t: Throwable) { false }
        }

        /** v437 ✈️ 170번: 등록 항공권(출발·도착 공항·도착 시각) 필터를 네이티브 지오펜스에 동기화 (PII 없음) */
        @JavascriptInterface
        fun syncFlightTicketsJson(json: String?): Boolean {
            return try { AirportGeofenceManager.saveTickets(this@MainActivity, json ?: "") } catch (t: Throwable) { false }
        }

        /** v435 📧 172번: 웹이 아직 못 가져간 공유 예약 메일이 있으면 꺼낸다 (한 번 꺼내면 비운다 · 메모리에만 둔다) */
        @JavascriptInterface
        fun pollSharedMail(): String {
            return try {
                if (pendingSharedMail.isNotEmpty()) return ""
                val t = queuedSharedMail
                queuedSharedMail = ""
                t
            } catch (t: Throwable) { "" }
        }

        /** v341 📺 자동 대화(마주 보고 대화) 중 화면이 꺼지지 않게 — JS(v341-final-fixes)가 모드에 맞춰 켜고 끈다 (FLAG_KEEP_SCREEN_ON) */
        @JavascriptInterface
        fun setKeepScreenOn(on: Boolean): Boolean {
            return try {
                ui.post {
                    try {
                        if (on) this@MainActivity.window.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                        else this@MainActivity.window.clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                    } catch (t: Throwable) { }
                }
                keepScreenOnRequested = on
                true
            } catch (t: Throwable) { false }
        }

        /** v283 🔐 워커 june-bee-ai 공유 앱 토큰 — 페이지가 AndroidNative.appToken() 으로 읽어 X-JB-App-Token 헤더에 넣는다 */
        @JavascriptInterface
        fun appToken(): String = try { BuildConfig.JB_APP_TOKEN } catch (t: Throwable) { "" }

        /**
         * v299 📷 사진 모양으로 똑같은 제품 찾기 (구글 렌즈) — 마지막 촬영·선택 사진(data:image/jpeg;base64,…)을
         *   캐시 cam/lens_shot.jpg 로 저장하고 FileProvider URI 로 연다.
         *   ① Google Lens 앱(com.google.ar.lens) ② Google 앱(com.google.android.googlequicksearchbox)
         *   ③ ACTION_SEND image/jpeg (공유/이미지 검색 앱 선택) 순서로 시도.
         *   돌려주는 값: "lens" | "google" | "send" | "noimg" | "failed"
         */
        @JavascriptInterface
        fun openLensImage(dataUrl: String?): String {
            val raw = (dataUrl ?: "").trim()
            if (raw.isEmpty()) return "noimg"
            val comma = raw.indexOf(',')
            val b64 = if (raw.startsWith("data:") && comma > 0) raw.substring(comma + 1) else raw
            if (b64.isEmpty()) return "noimg"
            val bytes = try {
                Base64.decode(b64, Base64.DEFAULT)
            } catch (t: Throwable) {
                return "noimg"
            }
            if (bytes.isEmpty()) return "noimg"
            val uri = try {
                val dir = File(cacheDir, "cam")
                if (!dir.exists()) dir.mkdirs()
                val shot = File(dir, "lens_shot.jpg")
                FileOutputStream(shot).use { out -> out.write(bytes) }
                FileProvider.getUriForFile(this@MainActivity, "$packageName.fileprovider", shot)
            } catch (t: Throwable) {
                Log.w(TAG, "v299 렌즈 사진 저장 실패: ${t.message}")
                return "failed"
            }
            val flag = Intent.FLAG_GRANT_READ_URI_PERMISSION
            // ① 구글 렌즈 앱 — com.google.ar.lens
            try {
                val lens = Intent("com.google.ar.lens").apply {
                    setPackage("com.google.ar.lens")
                    putExtra("uri", uri)
                    setDataAndType(uri, "image/jpeg")
                    addFlags(flag or Intent.FLAG_ACTIVITY_NEW_TASK)
                }
                if (lens.resolveActivity(packageManager) != null) {
                    ui.post { try { startActivity(lens) } catch (t: Throwable) { Log.w(TAG, "v299 lens 앱 열기 실패: ${t.message}") } }
                    return "lens"
                }
                val lensView = Intent(Intent.ACTION_VIEW).apply {
                    setDataAndType(uri, "image/jpeg")
                    setPackage("com.google.ar.lens")
                    addFlags(flag or Intent.FLAG_ACTIVITY_NEW_TASK)
                }
                if (lensView.resolveActivity(packageManager) != null) {
                    ui.post { try { startActivity(lensView) } catch (t: Throwable) { Log.w(TAG, "v299 lens view 실패: ${t.message}") } }
                    return "lens"
                }
            } catch (t: Throwable) {
                Log.w(TAG, "v299 lens 시도 실패: ${t.message}")
            }
            // ② 구글 앱 — 이미지 공유로 렌즈 검색
            try {
                val g = Intent(Intent.ACTION_SEND).apply {
                    type = "image/jpeg"
                    putExtra(Intent.EXTRA_STREAM, uri)
                    setPackage("com.google.android.googlequicksearchbox")
                    addFlags(flag)
                }
                if (g.resolveActivity(packageManager) != null) {
                    ui.post { try { startActivity(g) } catch (t: Throwable) { Log.w(TAG, "v299 google 앱 실패: ${t.message}") } }
                    return "google"
                }
            } catch (t: Throwable) {
                Log.w(TAG, "v299 google 시도 실패: ${t.message}")
            }
            // ③ 공유 시트 — ACTION_SEND image/jpeg
            try {
                val send = Intent(Intent.ACTION_SEND).apply {
                    type = "image/jpeg"
                    putExtra(Intent.EXTRA_STREAM, uri)
                    addFlags(flag)
                }
                ui.post { try { startActivity(Intent.createChooser(send, "Lens")) } catch (t: Throwable) { Log.w(TAG, "v299 send 실패: ${t.message}") } }
                return "send"
            } catch (t: Throwable) {
                Log.w(TAG, "v299 렌즈 열기 실패: ${t.message}")
                return "failed"
            }
        }

        /**
         * v365 (#21) 📤 글·링크 공유 — Android 기본 공유 시트(ACTION_SEND text/plain)로 카톡·문자·라인 등에 보낸다.
         *   반환: "ok" | "nocontent" | "failed"
         */
        @JavascriptInterface
        fun shareText(text: String?, title: String?): String {
            val tx = (text ?: "").trim()
            if (tx.isEmpty()) return "nocontent"
            return try {
                val tt = (title ?: "").trim()
                val send = Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_TEXT, tx)
                    if (tt.isNotEmpty()) putExtra(Intent.EXTRA_SUBJECT, tt)
                }
                ui.post {
                    try { startActivity(Intent.createChooser(send, if (tt.isNotEmpty()) tt else "Share")) } catch (t: Throwable) { Log.w(TAG, "v365 공유 시트 실패: ${t.message}") }
                }
                "ok"
            } catch (t: Throwable) {
                Log.w(TAG, "v365 글 공유 실패: ${t.message}")
                "failed"
            }
        }

        /**
         * v376 ④ 📤 명함 지갑 롱프레스 빠른 전송 — 지정한 앱 패키지로 ACTION_SEND(text/plain).
         *   · pkg = "com.kakao.talk" (카카오톡) · "jp.naver.line.android" (LINE) · 빈 문자열 = 일반 공유 시트
         *   반환: "ok" | "noapp"(해당 앱 미설치) | "nocontent" | "failed"
         */
        @JavascriptInterface
        fun shareToApp(pkg: String?, text: String?, title: String?): String {
            val tx = (text ?: "").trim()
            if (tx.isEmpty()) return "nocontent"
            return try {
                val tt = (title ?: "").trim()
                val p = (pkg ?: "").trim()
                val send = Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_TEXT, tx)
                    if (tt.isNotEmpty()) putExtra(Intent.EXTRA_SUBJECT, tt)
                    if (p.isNotEmpty()) setPackage(p)
                }
                if (p.isNotEmpty()) {
                    val can = try { send.resolveActivity(packageManager) != null } catch (t: Throwable) { false }
                    if (!can) return "noapp"
                }
                ui.post {
                    try {
                        if (p.isNotEmpty()) startActivity(send)
                        else startActivity(Intent.createChooser(send, if (tt.isNotEmpty()) tt else "Share"))
                    } catch (t: Throwable) { Log.w(TAG, "v376 앱 공유 실패: ${t.message}") }
                }
                "ok"
            } catch (t: Throwable) {
                Log.w(TAG, "v376 앱 공유 실패: ${t.message}")
                "failed"
            }
        }

        /**
         * v307 📤 여행 사진 일기 포스트카드 PNG 공유 — data:image/png;base64,… 를 캐시에 저장하고
         *   FileProvider URI 로 ACTION_SEND(image/png) 공유 시트를 연다.
         *   반환: "ok" | "noimg" | "failed"
         */
        @JavascriptInterface
        fun shareImage(dataUrl: String?, text: String?): String {
            val raw = (dataUrl ?: "").trim()
            if (raw.isEmpty()) return "noimg"
            val comma = raw.indexOf(',')
            val b64 = if (raw.startsWith("data:") && comma > 0) raw.substring(comma + 1) else raw
            if (b64.isEmpty()) return "noimg"
            val bytes = try { Base64.decode(b64, Base64.DEFAULT) } catch (t: Throwable) { return "noimg" }
            if (bytes.isEmpty()) return "noimg"
            val uri = try {
                val dir = File(cacheDir, "cam")
                if (!dir.exists()) dir.mkdirs()
                val shot = File(dir, "share_diary.png")
                FileOutputStream(shot).use { out -> out.write(bytes) }
                FileProvider.getUriForFile(this@MainActivity, "$packageName.fileprovider", shot)
            } catch (t: Throwable) {
                Log.w(TAG, "v307 공유 이미지 저장 실패: ${t.message}")
                return "failed"
            }
            return try {
                val flag = Intent.FLAG_GRANT_READ_URI_PERMISSION
                val send = Intent(Intent.ACTION_SEND).apply {
                    type = "image/png"
                    putExtra(Intent.EXTRA_STREAM, uri)
                    val tx = (text ?: "").trim()
                    if (tx.isNotEmpty()) putExtra(Intent.EXTRA_TEXT, tx)
                    clipData = android.content.ClipData.newRawUri("diary", uri)
                    addFlags(flag)
                }
                ui.post {
                    try { startActivity(Intent.createChooser(send, "Share")) } catch (t: Throwable) { Log.w(TAG, "v307 공유 시트 실패: ${t.message}") }
                }
                "ok"
            } catch (t: Throwable) {
                Log.w(TAG, "v307 공유 실패: ${t.message}")
                "failed"
            }
        }

        @JavascriptInterface
        fun version(): Int = 4

        /**
         * v280 📌 홈 화면 SOS 바로가기 추가 — Android 8.0+ ShortcutManager.requestPinShortcut.
         *   바로가기를 누르면 junebee://sos?sos=1 로 MainActivity 가 열려 SOS 모달이 바로 뜬다.
         *   반환: "ok" | "unsupported" | "failed"
         */
        @JavascriptInterface
        fun pinSosShortcut(): String {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return "unsupported"
            return try {
                val mgr = getSystemService(ShortcutManager::class.java) ?: return "unsupported"
                if (!mgr.isRequestPinShortcutSupported) return "unsupported"
                val intent = Intent(this@MainActivity, MainActivity::class.java).apply {
                    action = Intent.ACTION_VIEW
                    data = Uri.parse(SOS_SHORTCUT_URI)
                    putExtra(EXTRA_SOS_SHORTCUT, true)
                    putExtra("sos", "1")
                    addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                }
                val info = ShortcutInfo.Builder(this@MainActivity, SOS_SHORTCUT_ID)
                    .setShortLabel("🆘 SOS")
                    .setLongLabel("🆘 June bee SOS")
                    .setIcon(Icon.createWithResource(this@MainActivity, R.mipmap.ic_launcher))
                    .setIntent(intent)
                    .build()
                if (mgr.requestPinShortcut(info, null)) "ok" else "failed"
            } catch (t: Throwable) {
                Log.w(TAG, "v280 SOS 바로가기 실패: ${t.message}")
                "failed"
            }
        }

        // ─────────────────────────────────────────────────────────────
        //  v348 🐝 BeeChat (챕터 3) — 바로가기 · 알림 · FCM · 로그인 · 오류 보고
        //  JS 쪽 글루: modules/v342-beechat-native-bridge.js / v342-beechat-error-report.js
        // ─────────────────────────────────────────────────────────────

        /** 홈 화면에 BeeChat 바로가기 추가 — 반환 "ok" | "unsupported" | "failed" */
        @JavascriptInterface
        fun pinMessengerShortcut(): String = BeeChatShortcut.requestPin(this@MainActivity)

        /** v372 🔐 필수 권한 한눈에 보기 — 6종 상태 JSON {notif, battery, mic, cam, bt, loc} */
        @JavascriptInterface
        fun v372PermStatus(): String {
            return try {
                val o = org.json.JSONObject()
                o.put("notif", hasNotificationPermission())
                o.put("battery", isIgnoringBatteryOptimizations())
                o.put("mic", hasMicPermission())
                o.put("cam", checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED)
                o.put("bt", hasBtPermission())
                o.put("loc", hasLocation())
                o.toString()
            } catch (t: Throwable) { "" }
        }

        /** v372 🔐 필수 권한 1탭 허용 / 설정 열기 — 반환 "granted" | "requested" | "settings" | "unsupported" */
        @JavascriptInterface
        fun v372PermRequest(id: String): String {
            return try {
                when (id) {
                    "notif" -> if (hasNotificationPermission()) "granted" else { requestNotificationPermission(); "requested" }
                    "notif_settings" -> { openNotificationSettings(); "settings" }
                    "battery" -> if (isIgnoringBatteryOptimizations()) "granted" else { requestBatteryExemption(); "requested" }
                    "mic" -> if (hasMicPermission()) "granted" else { askMicIfNeeded(); "requested" }
                    "bt" -> if (hasBtPermission()) "granted" else { requestBtPermission(); "requested" }
                    "cam" -> if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) "granted" else {
                        ui.post { try { requestPermissions(arrayOf(Manifest.permission.CAMERA), REQ_V372_PERM) } catch (t: Throwable) { } }
                        "requested"
                    }
                    "loc" -> if (hasLocation()) "granted" else {
                        ui.post { try { requestPermissions(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION), REQ_V372_PERM) } catch (t: Throwable) { } }
                        "requested"
                    }
                    else -> "unsupported"
                }
            } catch (t: Throwable) { "failed" }
        }

        /** 알림 설정 화면을 연다 (알림 권한을 한 번 거부해 다시 물을 수 없을 때) */
        private fun openNotificationSettings() {
            try {
                val i = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O)
                    Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName)
                else Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName"))
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(i)
            } catch (t: Throwable) {
                try { startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } catch (t2: Throwable) { }
            }
        }

        /** 알림 모드 — "sound" | "vibrate" | "silent" */
        @JavascriptInterface
        fun beechatNotifMode(): String = BeeChatNotifications.mode(this@MainActivity)

        @JavascriptInterface
        fun beechatSetNotifMode(mode: String): String = BeeChatNotifications.setMode(this@MainActivity, mode)

        /** v374: 알림음 선택 — "clean"(비챗~ 기본) | "wasseo"(왔어!) */
        @JavascriptInterface
        fun beechatNotifSound(): String = BeeChatNotifications.soundVariant(this@MainActivity)

        @JavascriptInterface
        fun beechatSetNotifSound(variant: String): String = BeeChatNotifications.setSoundVariant(this@MainActivity, variant ?: "")

        /** v374: 알림음 하나만 미리 듣기(시스템 알림 없이 인앱 재생) — 알림음 선택 버튼용 */
        @JavascriptInterface
        fun beechatPreviewSound(variant: String): Boolean = try {
            val prev = BeeChatNotifications.soundVariant(this@MainActivity)
            BeeChatNotifications.setSoundVariant(this@MainActivity, variant ?: "")
            val ok = BeeChatNotifications.notifyInApp(this@MainActivity, "sound", "BeeChat", "")
            BeeChatNotifications.setSoundVariant(this@MainActivity, prev)
            ok
        } catch (t: Throwable) { false }

        /** v366 (#29): 전체 알림 ON/OFF — 네이티브 푸시·알림 차단 */
        @JavascriptInterface
        fun beechatAllNotify(): Boolean = BeeChatNotifications.allEnabled(this@MainActivity)

        @JavascriptInterface
        fun beechatSetAllNotify(on: Boolean): Boolean = BeeChatNotifications.setAllEnabled(this@MainActivity, on)

        /** 테스트 알림(모드 비우면 현재 모드) — true/false */
        @JavascriptInterface
        fun beechatTestNotification(mode: String): Boolean =
            try { BeeChatNotifications.showTest(this@MainActivity, if (mode == null) "" else mode) } catch (t: Throwable) { false }

        /** v369: 앱이 앞에 있을 때 새 쪽지 알림음·진동만 — mode("sound"|"vibrate"|"silent") · 전체 알림 OFF 존중 */
        @JavascriptInterface
        fun beechatNotifyInApp(mode: String, title: String, body: String, msgId: String): Boolean =
            try {
                BeeChatNotifications.notifyInApp(
                    this@MainActivity,
                    if (mode == null) "" else mode,
                    if (title == null) "BeeChat" else title,
                    if (body == null) "" else body
                )
            } catch (t: Throwable) { false }

        /** Android 14+ 전체화면 수신 알림 권한 여부 */
        @JavascriptInterface
        fun beechatCanFullScreen(): Boolean = BeeChatNotifications.canUseFullScreenIntent(this@MainActivity)

        /** FCM 등록 토큰 (없으면 "") */
        @JavascriptInterface
        fun beechatFcmToken(): String = BeeChatPush.token(this@MainActivity)

        /** 앱이 꺼져 있는 동안 쌓인 푸시 JSON 배열을 꺼내 간다 ("[]" 면 없음) */
        @JavascriptInterface
        fun beechatPushDrain(): String = BeeChatPush.drain(this@MainActivity)

        /** v367: Google 로그인 서버 client ID (Web OAuth client) — google-services.json 의 default_web_client_id → BuildConfig.CH3_GOOGLE_CLIENT_ID 순서, 없으면 "" */
        @JavascriptInterface
        fun beechatGoogleClientId(): String {
            try {
                val id = resources.getIdentifier("default_web_client_id", "string", packageName)
                if (id != 0) { val v = getString(id).trim(); if (v.isNotEmpty()) return v }
            } catch (t: Throwable) { Log.w(TAG, "beechatGoogleClientId 리소스 실패: ${t.message}") }
            return try { BuildConfig.CH3_GOOGLE_CLIENT_ID.trim() } catch (t2: Throwable) { "" }
        }

        /** Google 로그인 — 결과는 window.jb342AuthResult({kind:"google", ok, idToken, email, error}) */
        @JavascriptInterface
        fun beechatGoogleSignIn(serverClientId: String) {
            BeeChatFirebaseAuth.signInWithGoogle(this@MainActivity, serverClientId ?: "") { ok, idToken, email, error ->
                val o = org.json.JSONObject().put("kind", "google").put("ok", ok).put("error", error ?: "")
                    .put("idToken", idToken ?: "").put("email", email ?: "")
                postBeeChatAuthResult(o.toString())
            }
        }

        /** 전화 인증 시작 — 결과는 {kind:"phone_start", ok, verificationId, error} · 자동 인증되면 {kind:"phone_verify", ok, idToken} */
        @JavascriptInterface
        fun beechatPhoneStart(phone: String) {
            BeeChatFirebaseAuth.startPhone(this@MainActivity, phone ?: "",
                onCodeSent = { vid ->
                    val o = org.json.JSONObject().put("kind", "phone_start").put("ok", true)
                        .put("verificationId", vid).put("error", "")
                    postBeeChatAuthResult(o.toString())
                },
                onResult = { ok, idToken, error ->
                    val o = org.json.JSONObject().put("kind", "phone_verify").put("ok", ok)
                        .put("idToken", idToken ?: "").put("error", error ?: "")
                    postBeeChatAuthResult(o.toString())
                })
        }

        /** 전화 인증 코드 확인 — {kind:"phone_verify", ok, idToken, error} */
        @JavascriptInterface
        fun beechatPhoneVerify(code: String) {
            BeeChatFirebaseAuth.verifyPhoneCode(this@MainActivity, code ?: "") { ok, idToken, error ->
                val o = org.json.JSONObject().put("kind", "phone_verify").put("ok", ok)
                    .put("idToken", idToken ?: "").put("error", error ?: "")
                postBeeChatAuthResult(o.toString())
            }
        }

        /** 현재 Firebase ID 토큰 — {kind:"token", ok, idToken, uid, email, error} */
        @JavascriptInterface
        fun beechatIdToken(forceRefresh: Boolean) {
            BeeChatFirebaseAuth.idToken(this@MainActivity, forceRefresh) { ok, idToken, uid, email, error ->
                val o = org.json.JSONObject().put("kind", "token").put("ok", ok)
                    .put("idToken", idToken ?: "").put("uid", uid ?: "").put("email", email ?: "").put("error", error ?: "")
                postBeeChatAuthResult(o.toString())
            }
        }

        @JavascriptInterface
        fun beechatSignOut(): Boolean = BeeChatFirebaseAuth.signOut()

        /** 🐞 오류 보내기 1탭 — 결과는 즉시 문자열 "ok:<id>" | "fail:<reason>" (네트워크는 백그라운드 스레드) */
        @JavascriptInterface
        fun beechatSendErrorReport(note: String, jsTrace: String): String =
            BeeChatErrorReport.sendFromBridge(this@MainActivity, note ?: "", jsTrace ?: "")

        /** 최근 오류 로그 텍스트(기존 🐛 복사 버튼과 같은 것) — JS 가 trace 를 직접 만들 때 사용 */
        @JavascriptInterface
        fun beechatCrashBundle(): String = try { crashBundleText() } catch (t: Throwable) { "" }

        /**
         * v234 ⚡ 즉각 진동 — 수동 마이크 버튼(위 #micBtn · 아래 #micBtn2)의 pointerdown 0ms 순간에
         *   손가락이 눌렸다는 느낌을 준다. WebView 의 navigator.vibrate 보다 확실하게
         *   Vibrator 를 ui 스레드에서 바로 울린다 (VIBRATE 권한 있음 · 실패해도 조용히 false).
         */
        @JavascriptInterface
        fun haptic(ms: Int): Boolean {
            val dur = ms.coerceIn(1, 80).toLong()
            return try {
                val v: Vibrator? = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    val vm = getSystemService(VibratorManager::class.java)
                    vm?.defaultVibrator
                } else {
                    @Suppress("DEPRECATION")
                    getSystemService(Vibrator::class.java)
                }
                if (v == null || !v.hasVibrator()) return false
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    v.vibrate(VibrationEffect.createOneShot(dur, VibrationEffect.DEFAULT_AMPLITUDE))
                } else {
                    @Suppress("DEPRECATION")
                    v.vibrate(dur)
                }
                true
            } catch (t: Throwable) {
                Log.w(TAG, "haptic 실패: ${t.message}")
                false
            }
        }

        /**
         * v374: 키보드급 햅틱 — performHapticFeedback(KEYBOARD_TAP | LONG_PRESS) 우선, 실패하면 haptic(ms) 로 폴백.
         *   kind = "tap" (보내기 버튼 · 15ms) | "long" (꾹 누름 · 28ms)
         */
        @JavascriptInterface
        fun hapticFeedback(kind: String): Boolean {
            val k = (kind ?: "tap").lowercase(Locale.ROOT)
            val isLong = k == "long" || k == "longpress" || k == "long_press"
            try {
                ui.post {
                    try {
                        /* v375: 꾹 누름(long)은 기존 LONG_PRESS 보다 또렷하게 — VibrationEffect.createOneShot(50, 240)
                           (API 26+ · 미만은 vibrate(50)) + HEAVY_CLICK 보조.
                           v377: tap 도 직접 진동 — VibrationEffect.createOneShot(13, 190) 우선(기기/설정에 따라 KEYBOARD_TAP 이
                           조용히 무음이어도 울리게), 진동할 수 없거나 실패하면 기존 KEYBOARD_TAP → VIRTUAL_KEY 폴백. */
                        val v: Vibrator? = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                            getSystemService(VibratorManager::class.java)?.defaultVibrator
                        } else {
                            @Suppress("DEPRECATION")
                            getSystemService(Vibrator::class.java)
                        }
                        if (isLong) {
                            var done = false
                            if (v != null && v.hasVibrator()) {
                                try {
                                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                                        v.vibrate(VibrationEffect.createOneShot(50L, 240))
                                    } else {
                                        @Suppress("DEPRECATION")
                                        v.vibrate(50L)
                                    }
                                    done = true
                                } catch (t0: Throwable) { done = false }
                            }
                            if (!done) {
                                try { webView.performHapticFeedback(android.view.HapticFeedbackConstants.LONG_PRESS) } catch (t2: Throwable) { }
                                try { webView.performHapticFeedback(android.view.HapticFeedbackConstants.CONTEXT_CLICK) } catch (t3: Throwable) { }
                            }
                        } else {
                            var tapped = false
                            if (v != null && v.hasVibrator()) {
                                try {
                                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                                        v.vibrate(VibrationEffect.createOneShot(13L, 190))
                                    } else {
                                        @Suppress("DEPRECATION")
                                        v.vibrate(13L)
                                    }
                                    tapped = true
                                } catch (t4: Throwable) { tapped = false }
                            }
                            if (!tapped) {
                                val c = android.view.HapticFeedbackConstants.KEYBOARD_TAP
                                var ok = false
                                try { ok = webView.performHapticFeedback(c) } catch (t1: Throwable) { ok = false }
                                if (!ok) { try { webView.performHapticFeedback(android.view.HapticFeedbackConstants.VIRTUAL_KEY) } catch (t2: Throwable) { } }
                            }
                        }
                    } catch (t: Throwable) { Log.w(TAG, "hapticFeedback 실패: ${t.message}") }
                }
                return true
            } catch (t: Throwable) { return false }
        }

        /**
         * v374: 디지털 명함 → 휴대폰 연락처 저장 — 기본 주소록 입력 화면(ACTION_INSERT)에 이름(FN)·회사(ORG)·전화(TEL)·메모(도시/주소)를
         *   미리 채워 연다. 사용자가 [저장] 을 누르면 주소록에 들어간다 (권한 추가 없이 기본 연락처 앱으로).
         */
        @JavascriptInterface
        fun saveContact(name: String, org: String, phone: String, note: String): Boolean {
            return try {
                val nm = (name ?: "").trim(); val og = (org ?: "").trim(); val ph = (phone ?: "").trim(); val nt = (note ?: "").trim()
                if (nm.isEmpty() && ph.isEmpty()) return false
                val i = Intent(Intent.ACTION_INSERT).apply {
                    type = android.provider.ContactsContract.Contacts.CONTENT_TYPE
                    if (nm.isNotEmpty()) putExtra(android.provider.ContactsContract.Intents.Insert.NAME, nm)
                    if (og.isNotEmpty()) putExtra(android.provider.ContactsContract.Intents.Insert.COMPANY, og)
                    if (ph.isNotEmpty()) putExtra(android.provider.ContactsContract.Intents.Insert.PHONE, ph)
                    if (nt.isNotEmpty()) putExtra(android.provider.ContactsContract.Intents.Insert.NOTES, nt)
                    addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                }
                ui.post {
                    try { startActivity(i) } catch (t: Throwable) {
                        /* 연락처 앱이 없거나 막히면 연락처 선택 화면 대신 조용히 실패 */
                        Log.w(TAG, "saveContact 시작 실패: ${t.message}")
                    }
                }
                true
            } catch (t: Throwable) { Log.w(TAG, "saveContact 실패: ${t.message}"); false }
        }

        /* ================================================================
         * v375 📞 번역 전화 다이얼 「연락처」 탭 — 주소록(READ_CONTACTS)은 「연락처」 탭을 열 때만 묻는다
         *   (설치 시 강제 금지 · 거부/웹이면 앱 내 저장 연락처·명함만 표시)
         *   · contactsPermStatus()    → "granted" | "denied" | "prompt"
         *   · requestContactsPermission() → "granted" | "requested" (결과는 window.jb375OnContactsPerm(granted))
         *   · contactsJson()          → [{ n: 이름, p: 번호, g: 그룹 }] (최대 1200명 · 없으면 "[]")
         * ================================================================ */
        @JavascriptInterface
        fun contactsPermStatus(): String {
            return try {
                if (checkSelfPermission(Manifest.permission.READ_CONTACTS) == PackageManager.PERMISSION_GRANTED) "granted"
                else if (contactsPermAsked) "denied"
                else "prompt"
            } catch (t: Throwable) { "prompt" }
        }

        @JavascriptInterface
        fun requestContactsPermission(): String {
            return try {
                if (checkSelfPermission(Manifest.permission.READ_CONTACTS) == PackageManager.PERMISSION_GRANTED) "granted"
                else {
                    contactsPermAsked = true
                    ui.post { try { requestPermissions(arrayOf(Manifest.permission.READ_CONTACTS), REQ_CONTACTS) } catch (t: Throwable) { } }
                    "requested"
                }
            } catch (t: Throwable) { "failed" }
        }

        @JavascriptInterface
        fun contactsJson(): String {
            return try {
                if (checkSelfPermission(Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) return "[]"
                val out = org.json.JSONArray()
                /* ① 그룹 이름: GroupMembership(CONTACT_ID·GROUP_ROW_ID) → Groups(_ID·TITLE) */
                val groupName = HashMap<Long, String>()
                try {
                    val gTitle = HashMap<Long, String>()
                    val gc = contentResolver.query(android.provider.ContactsContract.Groups.CONTENT_URI,
                        arrayOf(android.provider.ContactsContract.Groups._ID, android.provider.ContactsContract.Groups.TITLE), null, null, null)
                    if (gc != null) {
                        while (gc.moveToNext()) {
                            val gid = gc.getLong(0); val ttl = (gc.getString(1) ?: "").trim()
                            if (ttl.isNotEmpty()) gTitle[gid] = ttl
                        }
                        gc.close()
                    }
                    val gmc = contentResolver.query(android.provider.ContactsContract.Data.CONTENT_URI,
                        arrayOf(android.provider.ContactsContract.Data.CONTACT_ID, android.provider.ContactsContract.CommonDataKinds.GroupMembership.GROUP_ROW_ID),
                        android.provider.ContactsContract.Data.MIMETYPE + "=?",
                        arrayOf(android.provider.ContactsContract.CommonDataKinds.GroupMembership.CONTENT_ITEM_TYPE), null)
                    if (gmc != null) {
                        while (gmc.moveToNext()) {
                            val cid = gmc.getLong(0); val grid = gmc.getLong(1)
                            val ttl = gTitle[grid]
                            if (ttl != null && !groupName.containsKey(cid)) groupName[cid] = ttl
                        }
                        gmc.close()
                    }
                } catch (tg: Throwable) { Log.w(TAG, "contacts group 읽기 실패: ${tg.message}") }
                /* ② 이름·번호 — 같은 사람의 번호가 여럿이면 첫 번호만 */
                val seen = HashSet<String>()
                val cur = contentResolver.query(android.provider.ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                    arrayOf(android.provider.ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME,
                        android.provider.ContactsContract.CommonDataKinds.Phone.NUMBER,
                        android.provider.ContactsContract.CommonDataKinds.Phone.CONTACT_ID), null, null, null)
                if (cur != null) {
                    while (cur.moveToNext() && out.length() < 1200) {
                        val nm = (cur.getString(0) ?: "").trim()
                        val ph = (cur.getString(1) ?: "").trim()
                        val cid = cur.getLong(2)
                        if (nm.isEmpty() && ph.isEmpty()) continue
                        val key = nm + "|" + ph
                        if (!seen.add(key)) continue
                        val o = org.json.JSONObject()
                        o.put("n", nm); o.put("p", ph); o.put("g", groupName[cid] ?: "")
                        out.put(o)
                    }
                    cur.close()
                }
                out.toString()
            } catch (t: Throwable) { Log.w(TAG, "contactsJson 실패: ${t.message}"); "[]" }
        }

        /**
         * v189: 화면(페이지)에서 남기는 동작 기록 — "사진 확인을 누르면 꺼져요" 의 그 직전 단계를 본다.
         *  페이지는 AndroidBridge.trace('menu:run') 처럼 부른다. 기록만 하고 아무것도 바꾸지 않는다.
         */
        @JavascriptInterface
        fun trace(name: String?) {
            val s = (name ?: "").trim()
            if (s.isEmpty()) return
            jbTrace("js: " + (if (s.length > 120) s.substring(0, 120) else s))
        }

        /**
         * v189 🐛 설정 맨 아래 '최근 오류 로그 복사' — 앱이 꺼졌던 이유(last_crash.txt · 그 전 것)와
         *  꺼지기 직전까지의 동작 기록을 글로 돌려준다. 없으면 빈 글자 (화면은 '저장된 오류 없음' 을 띄운다).
         */
        @JavascriptInterface
        fun getLastCrash(): String {
            return try { crashBundleText() } catch (t: Throwable) { "" }
        }

        /**
         * v167: 앱 데이터를 지워도 유지되는 기기 고유 ID (Settings.Secure.ANDROID_ID).
         *  - Pro 무료 체험 시작일이 앱 삭제·재설치로 쉽게 초기화되지 않게 하는 열쇠
         *  - 페이지는 이 값을 june_bee_device_id 로 적어 두고, 체험 기록에 기기 해시(june_bee_trial_device)를 붙인다
         *  - 서버(Worker KV/D1)에 기기별 시작일을 둘 때도 이 값을 그대로 쓴다
         */
        @JavascriptInterface
        fun getAndroidId(): String {
            return try {
                Settings.Secure.getString(contentResolver, Settings.Secure.ANDROID_ID) ?: ""
            } catch (t: Throwable) {
                Log.w(TAG, "getAndroidId 실패: ${t.message}")
                ""
            }
        }

        /**
         * v152: 브라우저(CORS)를 타지 않는 네이티브 HTTP POST.
         * 페이지의 fetch() 가 502(CORS 헤더 없음)·네트워크 단절에서 TypeError: Failed to fetch 로
         * 죽는 자리(사진·메뉴·라이브 AI)를 앱이 HttpURLConnection 으로 대신 보낸다.
         * 돌려주는 값 = {"ok":true,"status":200,"body":"..."} — 실제 HTTP status 와 본문 그대로.
         * JS 를 기다리게 하지 않으려고 네트워크는 작업 스레드에서 하고(최대 25초) 결과만 돌려준다.
         */
        @JavascriptInterface
        fun postJson(url: String?, headersJson: String?, bodyJson: String?): String {
            val u = (url ?: "").trim()
            if (!(u.startsWith("https://") || u.startsWith("http://"))) return postErrJson("bad_url")
            val headers = LinkedHashMap<String, String>()
            try {
                val o = JSONObject(headersJson ?: "{}")
                val keys = o.keys()
                while (keys.hasNext()) {
                    val k = keys.next()
                    val v = o.optString(k, "")
                    if (k.isNotBlank() && v.isNotEmpty()) headers[k] = v
                }
            } catch (t: Throwable) {
                Log.w(TAG, "postJson headers 무시: ${t.message}")
            }
            val body = bodyJson ?: ""
            var out = ""
            val latch = CountDownLatch(1)
            val worker = Thread {
                try {
                    out = httpPostJson(u, headers, body)
                } catch (t: Throwable) {
                    out = postErrJson("io:" + (t.message ?: "err"))
                } finally {
                    latch.countDown()
                }
            }
            worker.isDaemon = true
            worker.start()
            try {
                if (!latch.await(27, TimeUnit.SECONDS)) return postErrJson("timeout")
            } catch (e: InterruptedException) {
                return postErrJson("interrupted")
            }
            return if (out.isEmpty()) postErrJson("empty") else out
        }

        /**
         * v189: postJson 의 **기다리지 않는** 짝 — 이것이 메뉴판·영수증 "확인 누르면 앱이 꺼짐" 의 열쇠다.
         *
         *  · 예전(postJson)은 페이지(JS)가 결과를 받을 때까지 자바 다리 스레드에서 최대 27초를 기다렸고,
         *    그동안 페이지의 자바스크립트가 통째로 멈춰 있었다. 메뉴판 사진처럼 긴 요청이 실패하면
         *    재시도 3번 × 27초 = 최대 80초 동안 화면 엔진(렌더러)이 얼어붙어, MIUI 가 이를 회수해 버렸다
         *    (사용자에게는 "사진 확인을 누르면 앱이 꺼짐" 으로 보인다).
         *  · 이제는 즉시 돌아가고, 끝나면 'postResult' 이벤트(token·ok·status·body)로 알려 준다.
         *  · 실패·시간 초과도 반드시 한 번은 알린다 (페이지가 영원히 기다리지 않게).
         */
        @JavascriptInterface
        fun postJsonAsync(url: String?, headersJson: String?, bodyJson: String?, token: String?) {
            val t = (token ?: "").trim()
            if (t.isEmpty()) return
            val u = (url ?: "").trim()
            if (!(u.startsWith("https://") || u.startsWith("http://"))) {
                emit("postResult", "token" to t, "ok" to false, "status" to 0, "body" to "bad_url")
                return
            }
            val headers = LinkedHashMap<String, String>()
            try {
                val o = JSONObject(headersJson ?: "{}")
                val keys = o.keys()
                while (keys.hasNext()) {
                    val k = keys.next()
                    val v = o.optString(k, "")
                    if (k.isNotBlank() && v.isNotEmpty()) headers[k] = v
                }
            } catch (t2: Throwable) {
                Log.w(TAG, "postJsonAsync headers 무시: ${t2.message}")
            }
            val body = bodyJson ?: ""
            val th = Thread {
                var out = ""
                try {
                    out = httpPostJson(u, headers, body)
                } catch (t3: Throwable) {
                    out = postErrJson("io:" + (t3.message ?: "err"))
                }
                var ok = false
                var status = 0
                var text = out
                try {
                    val o = JSONObject(out)
                    ok = o.optBoolean("ok", false)
                    status = o.optInt("status", 0)
                    text = o.optString("body", "")
                } catch (t4: Throwable) { }
                if (text.length > 400000) text = text.substring(0, 400000)
                jbTrace("postAsync " + status + " " + text.length + "자")
                emit("postResult", "token" to t, "ok" to ok, "status" to status, "body" to text)
            }
            th.isDaemon = true
            th.start()
        }

        /**
         * v147: API 키·AI 설정 한 칸을 기기(SharedPreferences "jb_ai_prefs")에 적어 둔다.
         * value 가 비어 있으면 그 칸을 지운다.
         * 페이지는 키를 저장·삭제할 때마다 이걸 부른다 — 로컬 저장소가 비워져도 살아남게.
         */
        @JavascriptInterface
        fun savePref(key: String?, value: String?) {
            val k = (key ?: "").trim()
            if (k.isEmpty()) return
            try {
                val e = aiPrefs.edit()
                if (value == null || value.isEmpty()) e.remove(k) else e.putString(k, value)
                e.apply()
            } catch (t: Throwable) {
                Log.w(TAG, "savePref 실패: ${t.message}")
            }
        }

        /** v147: 기기에 적어 둔 API 키·AI 설정을 전부 JSON 한 덩어리로 돌려준다 (부팅 때 페이지가 채운다). */
        @JavascriptInterface
        fun loadAllPrefs(): String {
            return try {
                val o = JSONObject()
                for (e in aiPrefs.all) {
                    val k = e.key
                    val v = e.value
                    if (k != null && v is String && v.isNotEmpty()) o.put(k, v)
                }
                o.toString()
            } catch (t: Throwable) {
                Log.w(TAG, "loadAllPrefs 실패: ${t.message}")
                "{}"
            }
        }

        /** v147: 기기에 적어 둔 설정 한 칸을 지운다 (페이지에서 키를 지웠을 때). */
        @JavascriptInterface
        fun removePref(key: String?) {
            val k = (key ?: "").trim()
            if (k.isEmpty()) return
            try {
                aiPrefs.edit().remove(k).apply()
            } catch (t: Throwable) {
                Log.w(TAG, "removePref 실패: ${t.message}")
            }
        }

        /**
         * v119: 클립보드에 있는 글자(무료 Gemini 키)를 읽어 간다.
         * 웹뷰의 navigator.clipboard.readText() 가 막혔을 때 '📋 붙여넣기' 가 이걸 쓴다.
         * 클립보드 읽기는 주 스레드에서 해야 하므로 runOnUiThread 로 돌리고 결과를 기다린다.
         */
        @JavascriptInterface
        fun readClipboard(): String {
            if (Looper.myLooper() == Looper.getMainLooper()) return readClipboardNow()
            val latch = java.util.concurrent.CountDownLatch(1)
            var out = ""
            ui.post {
                try {
                    out = readClipboardNow()
                } catch (e: Exception) {
                    out = ""
                } finally {
                    latch.countDown()
                }
            }
            try {
                if (!latch.await(1200, TimeUnit.MILLISECONDS)) out = ""
            } catch (e: Exception) {
                // 시간이 지나면 빈 값으로 넘긴다
            }
            return out
        }

        /**
         * v296: 클립보드 읽기 진단 JSON — {"ok":true,"text":"...","reason":"ok"}
         * reason: ok | empty | no_clip | timeout | exception | no_focus
         * · 웹뷰의 AndroidNative.readClipboardInfo() 로 readClipboard() 결과가 빈 이유를 구분한다.
         * · 기존 readClipboard(): String 시그니처는 그대로 호환 유지한다.
         */
        @JavascriptInterface
        fun readClipboardInfo(): String {
            if (Looper.myLooper() == Looper.getMainLooper()) return readClipboardInfoNow()
            val latch = CountDownLatch(1)
            var out = ""
            ui.post {
                try {
                    out = readClipboardInfoNow()
                } catch (t: Throwable) {
                    out = clipboardInfoJson(false, "", "exception")
                } finally {
                    latch.countDown()
                }
            }
            return try {
                if (latch.await(1200, TimeUnit.MILLISECONDS)) out else clipboardInfoJson(false, "", "timeout")
            } catch (e: InterruptedException) {
                Thread.currentThread().interrupt()
                clipboardInfoJson(false, "", "timeout")
            } catch (e: Exception) {
                clipboardInfoJson(false, "", "timeout")
            }
        }

        private fun clipboardInfoJson(ok: Boolean, text: String, reason: String): String = try {
            JSONObject().put("ok", ok).put("text", text).put("reason", reason).toString()
        } catch (t: Throwable) {
            if (ok) "{\"ok\":true,\"text\":\"\",\"reason\":\"ok\"}" else "{\"ok\":false,\"text\":\"\",\"reason\":\"exception\"}"
        }

        /** v296: clip.itemCount 전체를 돌며 item.text → coerceToText → htmlText(태그 제거) 순으로 읽는다 */
        private fun readClipboardText(clip: ClipData): String {
            val count = clip.itemCount
            for (i in 0 until count) {
                val item = try { clip.getItemAt(i) } catch (t: Throwable) { null } ?: continue
                val plain = try { item.text?.toString()?.trim().orEmpty() } catch (t: Throwable) { "" }
                if (plain.isNotEmpty()) return plain
                val coerced = try { item.coerceToText(this@MainActivity)?.toString()?.trim().orEmpty() } catch (t: Throwable) { "" }
                if (coerced.isNotEmpty()) return coerced
                val html = try { item.htmlText?.toString().orEmpty() } catch (t: Throwable) { "" }
                if (html.isNotEmpty()) {
                    val stripped = html
                        .replace(Regex("<[^>]*>"), " ")
                        .replace("&nbsp;", " ")
                        .replace("&amp;", "&")
                        .replace("&lt;", "<")
                        .replace("&gt;", ">")
                        .replace("&quot;", "\"")
                        .replace("&#39;", "'")
                        .replace(Regex("\\s+"), " ")
                        .trim()
                    if (stripped.isNotEmpty()) return stripped
                }
            }
            return ""
        }

        private fun readClipboardInfoNow(): String {
            return try {
                if (!hasWindowFocus()) return clipboardInfoJson(false, "", "no_focus")
                val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                val clip = cm.primaryClip ?: return clipboardInfoJson(false, "", "no_clip")
                if (clip.itemCount <= 0) return clipboardInfoJson(false, "", "no_clip")
                val text = readClipboardText(clip)
                if (text.isNotEmpty()) clipboardInfoJson(true, text, "ok")
                else clipboardInfoJson(false, "", "empty")
            } catch (e: SecurityException) {
                Log.w(TAG, "readClipboardInfo SecurityException: ${e.message}")
                clipboardInfoJson(false, "", "exception")
            } catch (e: Exception) {
                Log.w(TAG, "readClipboardInfo 실패: ${e.message}")
                clipboardInfoJson(false, "", "exception")
            }
        }

        /**
         * v161: 글자를 클립보드에 넣는다 (택시 예약 캡처에서 읽은 호텔명·주소 자동 복사).
         * 웹뷰의 navigator.clipboard.writeText 는 사용자가 누른 동작 없이는 막히므로,
         * AI 가 사진을 읽고 나서 혼자 복사할 때는 이 다리를 쓴다 (JS copyToClipboard 1순위).
         */
        @JavascriptInterface
        fun copyText(text: String?): Boolean {
            val s = text ?: ""
            if (s.isEmpty()) return false
            var ok = false
            val job = Runnable {
                try {
                    val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                    cm.setPrimaryClip(ClipData.newPlainText("June bee", s))
                    ok = true
                } catch (e: Exception) {
                    Log.w(TAG, "copyText 실패: ${e.message}")
                }
            }
            if (Looper.myLooper() == Looper.getMainLooper()) {
                job.run()
            } else {
                val latch = java.util.concurrent.CountDownLatch(1)
                ui.post { job.run(); latch.countDown() }
                try {
                    latch.await(400, java.util.concurrent.TimeUnit.MILLISECONDS)
                } catch (e: Exception) {
                    // 시간이 지나면 복사 실패로 넘긴다
                }
            }
            return ok
        }

        private fun readClipboardNow(): String = try {
            val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
            val clip = cm.primaryClip
            if (clip == null || clip.itemCount <= 0) "" else readClipboardText(clip)
        } catch (e: Exception) {
            ""
        }

        /**
         * v165: 🐝 홈 화면 위젯의 버튼 글자를 지금 언어로 바꾼다.
         * 페이지가 언어를 바꿀 때마다 부른다 (v165WidgetSync → AND.updateWidgetLangs).
         * 예: updateWidgetLangs("🇰🇷 한국어", "🇹🇭 태국어") → 위젯 카드 두 버튼이 바로 바뀐다.
         */
        @JavascriptInterface
        fun updateWidgetLangs(leftLabel: String?, rightLabel: String?): Boolean = try {
            // 위젯은 화면(메인 스레드)에서 그리는 것이 안전하다 — 다리 스레드에서 넘긴다
            ui.post { QuickTranslateWidget.saveLangs(this@MainActivity, leftLabel, rightLabel) }
            true
        } catch (e: Exception) {
            Log.w(TAG, "updateWidgetLangs: ${e.message}")
            false
        }

        /**
         * v181: 위젯 버튼 이름표와 함께 언어 코드(ko/en/th …)도 저장한다.
         * 바탕화면 위 미니 번역 팝업(WidgetMiniTranslateActivity)이 듣기·번역·읽기에 쓴다.
         * 페이지 v165WidgetSync → AND.updateWidgetCodes(leftCode, rightCode).
         */
        @JavascriptInterface
        fun updateWidgetCodes(leftCode: String?, rightCode: String?): Boolean = try {
            ui.post { QuickTranslateWidget.saveCodes(this@MainActivity, leftCode, rightCode) }
            true
        } catch (e: Exception) {
            Log.w(TAG, "updateWidgetCodes: ${e.message}")
            false
        }

        /**
         * v185: 미니 번역 팝업에서 언어를 바꿨는지 앱이 확인한다 —
         * {"leftLabel":"🇰🇷 한국어","rightLabel":"🇹🇭 ไทย","leftCode":"ko","rightCode":"th","stamp":1797...}
         * 페이지는 stamp 가 마지막으로 반영한 값보다 새로울 때만 언어를 따라간다.
         */
        @JavascriptInterface
        fun getWidgetLangs(): String = try {
            QuickTranslateWidget.widgetLangsJson(this@MainActivity)
        } catch (e: Exception) {
            Log.w(TAG, "getWidgetLangs: ${e.message}")
            "{}"
        }

        /**
         * v181: 앱에서 번역이 끝나면 위젯 카드에 최근 원문·번역문을 함께 보여 준다.
         * 페이지 v165WidgetRecent → AND.updateWidgetRecent(src, tgt, srcLabel, tgtLabel).
         */
        @JavascriptInterface
        fun updateWidgetRecent(src: String?, tgt: String?, srcLabel: String?, tgtLabel: String?): Boolean = try {
            ui.post { QuickTranslateWidget.saveRecent(this@MainActivity, src, tgt, srcLabel, tgtLabel) }
            true
        } catch (e: Exception) {
            Log.w(TAG, "updateWidgetRecent: ${e.message}")
            false
        }

        @JavascriptInterface
        fun ttsAvailable(): Boolean = ttsReady

        @JavascriptInterface
        fun speechAvailable(): Boolean = try {
            WhisperEngine.available(this@MainActivity) ||
                SpeechRecognizer.isRecognitionAvailable(this@MainActivity)
        } catch (e: Exception) {
            false
        }

        /** 지금 어떤 엔진으로 알아듣는지 (whisper | whisper-downloading | google | none) */
        @JavascriptInterface
        fun speechEngine(): String = when {
            WhisperEngine.available(this@MainActivity) && WhisperEngine.hasModel(this@MainActivity) -> "whisper"
            WhisperEngine.available(this@MainActivity) -> "whisper-downloading"
            try {
                SpeechRecognizer.isRecognitionAvailable(this@MainActivity)
            } catch (e: Exception) {
                false
            } -> "google"
            else -> "none"
        }

        @JavascriptInterface
        fun translateAvailable(): Boolean = true

        @JavascriptInterface
        fun isOnline(): Boolean = isNetworkAvailable()

        /** 폰의 블루투스가 지금 실제로 켜져 있는지 (상태바 ÿ 아이콘 색에 쓰기) */
        @JavascriptInterface
        fun isBluetoothEnabled(): Boolean = bluetoothEnabled()

        @JavascriptInterface
        fun hasMicPermission(): Boolean =
            checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED

        @JavascriptInterface
        fun requestMicPermission() {
            ui.post { askMicIfNeeded() }
        }

        /* ==== v263 🔐 처음 핸즈프리(주머니) 모드 켤 때 시스템 창으로 바로 권한을 묻는다 (준 요청 2026-12-20 07:44) ====
           · hasBtPermission() — 블루투스 "근처 기기"(BLUETOOTH_CONNECT · Android 12+) 가 이미 허용됐는지
           · requestBtPermission() — 없으면 시스템 권한 창을 띄우고 false · 이미 있으면 true */
        @JavascriptInterface
        fun hasBtPermission(): Boolean {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) return true
            return try {
                checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED
            } catch (t: Throwable) { false }
        }

        @JavascriptInterface
        fun requestBtPermission(): Boolean {
            if (hasBtPermission()) return true
            ui.post {
                try {
                    requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), REQ_BT)
                } catch (t: Throwable) {
                    Log.w(TAG, "v263 블루투스 권한 요청 실패: ${t.message}")
                }
            }
            return false
        }

        @JavascriptInterface
        fun setBluetoothPreferred(enabled: Boolean): Boolean {
            btPreferred = enabled
            if (!enabled) {
                // v135: 끄면 지금 걸려 있는 이어폰 통화 라우팅도 바로 풀어 기본 스피커·마이크로 돌린다
                // v198: 이어폰 우선을 끄면 통화(VOICE_COMMUNICATION) 포커스도 함께 반납한다
                // v250 🎧 다시 켰을 때 바로 쓸 수 있게 SCO 폴백 타이머·cold start 도 초기화
                scoBlockedUntil = 0L
                btColdStart = false
                ui.post { abandonAudioFocus(force = true); releaseBluetoothMic(force = true) }
                return true
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
                checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED
            ) {
                ui.post { requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), REQ_BT) }
                return false
            }
            // v135: 켜 두었다고 지금 라우팅을 걸지 않는다 — 듣기 시작할 때(beginListen)만 이어폰 마이크를 켜서
            //   평소에는 이어폰 음악이 계속 나오게 한다.
            WhisperSpeech.bluetoothMic = false
            return true
        }

        /* ---- v199 🔇 무음 직접 마이크(Whisper) 우선 — ⚙️ 설정 토글 ----
           준 요청(2026-12-18): "구글 인식기를 쓰면 삼성에서 음량이 내려갔다 올라오고 '띠리띡' 소리가 나요"
             · 켜면 구글 SpeechRecognizer 를 아예 걸지 않고 AudioRecord(VOICE_RECOGNITION) 로 받아 적는다
               (OS 미디어 음량 변화·인식기 시작/끝 비프음이 없다)
             · 끄면 예전처럼 구글 인식기 우선 (정확도 우선 — 삼성 음량 바는 그대로 생길 수 있다)
             · 값은 jb_ai_prefs 에 남아 앱을 꺼도 유지된다. 기본값은 켜짐 */
        @JavascriptInterface
        fun setWhisperFirst(on: Boolean): Boolean {
            return try {
                aiPrefs.edit().putBoolean(KEY_WHISPER_FIRST, on).apply()
                Log.i(TAG, "whisperFirst(무음 직접 마이크) = $on")
                on
            } catch (e: Exception) {
                Log.w(TAG, "whisperFirst 저장 실패: ${e.message}")
                false
            }
        }

        @JavascriptInterface
        fun isWhisperFirst(): Boolean = whisperFirstOn()

        /* ---- v200 📱 온디바이스 SpeechRecognizer 우선 — ⚙️ 설정 토글 ----
           Android 12+ 에서 SpeechRecognizer.createOnDeviceSpeechRecognizer(this) 로 먼저 듣는다.
           · 켜면(기본) 기기 안 인식기 → 이 언어를 지원하지 않거나 첫 시도에 실패하면 표준(구글) 인식기로 자동 전환
           · 끄면 예전처럼 표준 SpeechRecognizer 만 쓴다 (온라인 정확도 우선) */
        @JavascriptInterface
        fun setOnDeviceSpeech(on: Boolean): Boolean {
            return try {
                aiPrefs.edit().putBoolean(KEY_ON_DEVICE_SR, on).apply()
                Log.i(TAG, "onDeviceSpeech(기기 내 인식기 우선) = $on")
                on
            } catch (e: Exception) {
                Log.w(TAG, "onDeviceSpeech 저장 실패: ${e.message}")
                false
            }
        }

        @JavascriptInterface
        fun isOnDeviceSpeech(): Boolean = onDeviceSpeechOn()

        /* ---- v201 ⚡ 무음 고성능 마이크(Deepgram Nova-3) 우선 — ⚙️ 설정 토글 ----
           · 켜면 AudioRecord 직접 마이크로 받아 Deepgram Nova-3 에 올려 받아 적는다
             (삼성 OS 음량 바·'띠리띡' 비프음이 없다 · 인터넷 필요)
           · 끄면 v200 과 똑같이 온디바이스/구글 SpeechRecognizer 로 듣는다
           · 값은 jb_ai_prefs 에 남아 앱을 꺼도 유지된다. 기본값은 켜짐 */
        @JavascriptInterface
        fun setDeepgramFirst(on: Boolean): Boolean {
            return try {
                aiPrefs.edit().putBoolean(KEY_DEEPGRAM_FIRST, on).apply()
                Log.i(TAG, "deepgramFirst(무음 고성능 마이크) = $on")
                on
            } catch (e: Exception) {
                Log.w(TAG, "deepgramFirst 저장 실패: ${e.message}")
                false
            }
        }

        @JavascriptInterface
        fun isDeepgramFirst(): Boolean = deepgramFirstOn()

        /** v349: release 빌드 판별 (BuildConfig.DEBUG) — JS 테스트 모드 저장소 제한(sessionStorage)에 쓴다 */
        @JavascriptInterface
        fun isDebugBuild(): Boolean = BuildConfig.DEBUG

        /** v349 🆓 등급 동기화 — 무료 등급이면 공용 Deepgram 과금을 막고 기기 인식기/FreeTransActivity 로 보낸다 */
        @JavascriptInterface
        fun setTier(tier: String) {
            try { freeTierNoDeepgram = tier.trim().lowercase() == "free" } catch (t: Throwable) { }
        }

        /** Deepgram 키가 있는지 (사용자가 넣은 키 → BuildConfig 순서) — 화면이 '키 없음' 안내에 쓴다 */
        @JavascriptInterface
        fun hasDeepgramKey(): Boolean = activeDeepgramKey().isNotBlank()

        /** v306: 사용자가 직접 넣은 Deepgram 키가 있는지 — AI 튜터는 이 키가 있을 때만 정밀 음성인식(Deepgram)을 쓴다
         *   (무료·본인 Gemini 키 사용자는 폰 내장 SpeechRecognizer 우선 — Deepgram 비용 방어) */
        @JavascriptInterface
        fun hasOwnDeepgramKey(): Boolean = try {
            (aiPrefs.getString(KEY_DEEPGRAM_KEY, "") ?: "").isNotBlank()
        } catch (e: Exception) {
            false
        }

        /**
         * v135: 자동 대화 모드(dialogOn) · AI 음성 대화(aiVoiceActive)처럼 턴을 이어서 듣는 중에는
         * 이어폰 마이크(SCO)를 턴 사이에 끊지 말고 유지한다. 수동 모드로 돌아오면 페이지가 false 로 알려 주고,
         * 그때 바로 MODE_NORMAL 로 풀어 이어폰 음악이 다시 나온다.
         */
        @JavascriptInterface
        fun setBluetoothKeep(on: Boolean) {
            btKeepSession = on
            if (on) {
                // v198: 오디오 포커스(USAGE_VOICE_COMMUNICATION)는 이어폰 마이크를 실제로 쓸 때만 잡는다.
                //   블루투스가 꺼졌거나 이어폰이 없거나 이어폰 우선이 꺼져 있으면 포커스를 잡지 않는다 —
                //   삼성 OneUI 는 이 포커스를 잡으면 통화·미디어 음량 막대를 띄우고 음량이 바뀐다.
                //   폰 스피커·마이크로 번역할 때는 아무것도 하지 않는다 (MODE_IN_COMMUNICATION 도 걸지 않는다).
                ui.post {
                    if (canUseBluetoothMic()) requestAudioFocus() else abandonAudioFocus()
                }
                return
            }
            ui.post {
                // v135: 수동 모드로 돌아오면 포커스를 반납해 음악이 다시 나오게 한다
                abandonAudioFocus()
                // 녹음 중이면 그 문장이 끝날 때(onEnd) 라우팅이 풀린다 — 듣던 소리를 중간에 끊지 않는다
                if (speech?.isRunning != true) releaseBluetoothMic()
            }
        }

        /** 상단 ᛒ: 기기 블루투스 설정을 바로 열고, 연결되면 이어폰 마이크·스피커로 잡는다. */
        @JavascriptInterface
        fun openBluetoothSettings() {
            btPreferred = true
            ui.post {
                try {
                    startActivity(
                        Intent(Settings.ACTION_BLUETOOTH_SETTINGS)
                            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    )
                    emit("intent", "kind" to "bluetooth", "ok" to true)
                } catch (e: Exception) {
                    Log.w(TAG, "블루투스 설정 열기 실패: ${e.message}")
                    emit("intent", "kind" to "bluetooth", "ok" to false)
                }
            }
        }

        /* ---- v176 🛂 입국심사 사이트 인앱 브라우저 ----
           준 요청(2026-12-16): "입국심사 사이트도 앱 안에서 열리게 · QR·화면은 자동 저장"
             · 앱(APK)에서는 외부 크롬 대신 앱 안 전용 WebView 로 연다 (웹 브라우저는 그대로 window.open)
             · 상단 줄 = 제목 · 📸 이 화면 바로 저장 · ✕ 닫기
             · 사이트에서 QR·PDF 를 내려받으면 DownloadListener 가 받아서 페이지로 넘긴다
               → window.jb176EntryFileSaved(dataUrl, 파일명) → 입국심사 서류 칸에 자동 저장
           돌려주는 값: 앱 안에서 열었는지 (false 면 페이지가 window.open 으로 넘어간다) */
        @JavascriptInterface
        fun openEntryWebView(url: String?, title: String?): Boolean {
            val u = (url ?: "").trim()
            if (!u.startsWith("http://") && !u.startsWith("https://")) return false
            val t = (title ?: "").trim()
            ui.post { showEntryWebView(u, t) }
            return true
        }

        /* ---- v225 🛍️ 인앱 팝업 브라우저 — 라이브 쇼핑·약국·면세 링크용
           준 요청(2026-12-19): "쇼핑·약국·면세 링크를 앱 안에서 열고 뒤로 가기 한 번에 라이브로 복귀"
             · 외부 브라우저 대신 앱 안 WebView 팝업(상단 ← 닫기) — androidx.browser CustomTabs 가 캐시에 없어
               안드로이드 기본 WebView Dialog 로 구현 (뒤로 가기 한 번에 닫고 라이브로 돌아온다)
             · 돌려주는 값: 앱 안에서 열었는지 (false 면 페이지가 window.open 으로 넘어간다) */
        @JavascriptInterface
        fun openInAppBrowser(url: String?, title: String?): Boolean {
            val u = (url ?: "").trim()
            /* v366 (#38): 스킴 대소문자(HTTPS://)도 받는다 — 예약 링크가 외부 Chrome 으로 새던 문제 방지 */
            val lu = u.take(8).lowercase(Locale.ROOT)
            if (!lu.startsWith("http://") && !lu.startsWith("https://")) return false
            val t = (title ?: "").trim()
            ui.post { showAppBrowser(u, t) }
            return true
        }

        /* ---- v233 🌐 인앱 브라우저 자동 번역 — 도착 언어(tl: ko·en·ja·zh·th·vi·es)를 함께 받는다
             · 위 2인자 openInAppBrowser 는 기존 그대로 두고(이름이 달라야 WebView JS 브리지에서 확실히 불린다)
             · 페이지는 Native.openInAppBrowser(url, title) 안에서 지금 앱 언어를 골라 이 함수를 먼저 부른다 */
        @JavascriptInterface
        fun openInAppBrowserLang(url: String?, title: String?, targetLang: String?): Boolean {
            val u = (url ?: "").trim()
            val lu = u.take(8).lowercase(Locale.ROOT)
            if (!lu.startsWith("http://") && !lu.startsWith("https://")) return false
            val t = (title ?: "").trim()
            val tl = (targetLang ?: "").trim()
            ui.post { showAppBrowser(u, t, tl) }
            return true
        }

        /* ---- v383 🛍️ 클룩 원터치 — 앱 안에서 자동 번역 없이 원문 그대로 (AID 150406)
             · 기존 인앱 브라우저(showAppBrowser)의 자동 번역 ON 기본값은 그대로 두고,
               클룩처럼 기계번역이 가격·예약 UI를 망가뜨리는 페이지에만 번역 OFF 로 연다 (v383-booking-klook) */
        @JavascriptInterface
        fun openInAppBrowserLangNoTr(url: String?, title: String?, targetLang: String?): Boolean {
            val u = (url ?: "").trim()
            val lu = u.take(8).lowercase(Locale.ROOT)
            if (!lu.startsWith("http://") && !lu.startsWith("https://")) return false
            val t = (title ?: "").trim()
            val tl = (targetLang ?: "").trim()
            ui.post { showAppBrowser(u, t, tl, false, true) }
            return true
        }

        /* ---- v311 🛍️ AI 쇼핑 링크 전용 인앱 브라우저 — ← 'AI 쇼핑으로' 버튼과 복귀 알림
             · 링크 화면에서 ← 한 번(또는 ✕)으로 닫으면 메인 페이지에 jb311AfterLinkReturn() 을 알려
               이전 AI 쇼핑 결과 카드 화면을 그대로 되살린다 */
        @JavascriptInterface
        fun openShopBrowser(url: String?, title: String?, targetLang: String?): Boolean {
            val u = (url ?: "").trim()
            val lu = u.take(8).lowercase(Locale.ROOT)
            if (!lu.startsWith("http://") && !lu.startsWith("https://")) return false
            val t = (title ?: "").trim()
            val tl = (targetLang ?: "").trim()
            ui.post { showAppBrowser(u, t, tl, true) }
            return true
        }

        /**
         * 페이지에서 만든 바깥 링크(구글 지도 길찾기·카카오톡·텔레그램 등)를 기기 앱으로 연다.
         * v178: Boolean 을 돌려준다 — JS 의 `if(AND.openExternalUrl(url)) return;` 이
         *   이제 실제로 열렸는지 알 수 있다 (예전엔 늘 undefined 라 지도 열기가 조용히 실패했다).
         * v186 제보: "🍽️ 주변 맛집 · 💬 수다방이 안 열린다"
         *   → Android 11+ 패키지 가시성에 ACTION_VIEW 스킴이 없어 resolveActivity() 가 늘 null 이었고,
         *     `if (!can) return false` 가 모든 https 링크를 조용히 막았다.
         *     이제는 resolveActivity 로 미리 막지 않고 startActivity 를 그대로 시도한다.
         *     (AndroidManifest 의 <queries> 에 https·http·geo·tel·mailto 를 적어 두었다)
         *     정말로 열 앱이 없어 ActivityNotFoundException 이 났을 때만 안내를 띄운다.
         */
        /**
         * v215 🆘 긴급 문자 — 여권 정보에 저장한 비상 연락처(phone, 여러 명은 쉼표 구분)와
         * 위치·지도 링크·사용자 문구가 채워진 문자 앱 작성 화면을 바로 연다 (sms:).
         * phone 이 비어 있으면 받는 사람 없이 문자 앱만 연다.
         */
        @JavascriptInterface
        fun openSms(phone: String, body: String): Boolean {
            val p = (phone ?: "").trim().replace(" ", "")
            val text = body ?: ""
            return try {
                val uri = android.net.Uri.parse("sms:" + p)
                val i = Intent(Intent.ACTION_SENDTO, uri).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                if (text.isNotEmpty()) i.putExtra("sms_body", text)
                startActivity(i)
                true
            } catch (e1: Exception) {
                try {
                    // 일부 문자 앱은 ACTION_SENDTO 대신 ACTION_VIEW 로 sms: URI 를 연다
                    val u = android.net.Uri.parse(
                        "sms:" + p + "?body=" + android.net.Uri.encode(text)
                    )
                    startActivity(Intent(Intent.ACTION_VIEW, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    true
                } catch (e2: Exception) {
                    Log.w(TAG, "긴급 문자 열기 실패: ${e2.message}")
                    false
                }
            }
        }

        /**
         * v256 ✉️ 오류 로그 보내기 — 최근 오류 로그(getLastCrash · 오류 코드 포함)를 메일 앱 작성 화면에 채워 연다.
         *  받는사람 junseongwon544@gmail.com · 제목·본문은 화면(JS v256ErrMailSend)이 넘긴다.
         *  1) ACTION_SENDTO mailto:…?subject=&body= (메일 앱만 받는다)
         *  2) 실패하면 ACTION_SEND text/plain + EXTRA_EMAIL/EXTRA_SUBJECT/EXTRA_TEXT
         *  3) 둘 다 실패하면 false → 화면이 「메일 앱을 찾을 수 없어요」 토스트
         */
        @JavascriptInterface
        fun sendErrorMail(subject: String?, body: String?): Boolean {
            val subj = subject ?: ""
            val text = body ?: ""
            val to = "junseongwon544@gmail.com"
            return try {
                val uri = Uri.parse("mailto:" + to + "?subject=" + Uri.encode(subj) + "&body=" + Uri.encode(text))
                val i = Intent(Intent.ACTION_SENDTO, uri)
                i.putExtra(Intent.EXTRA_EMAIL, arrayOf(to))
                i.putExtra(Intent.EXTRA_SUBJECT, subj)
                i.putExtra(Intent.EXTRA_TEXT, text)
                startActivity(i)
                Log.i(TAG, "v256 오류 로그 메일 작성 열기 mailto len=" + text.length)
                try { jbTrace("mail:open mailto " + text.length) } catch (t: Throwable) { }
                true
            } catch (e1: Exception) {
                try {
                    val i2 = Intent(Intent.ACTION_SEND)
                    i2.type = "text/plain"
                    i2.putExtra(Intent.EXTRA_EMAIL, arrayOf(to))
                    i2.putExtra(Intent.EXTRA_SUBJECT, subj)
                    i2.putExtra(Intent.EXTRA_TEXT, text)
                    startActivity(Intent.createChooser(i2, "오류 로그 보내기"))
                    Log.i(TAG, "v256 오류 로그 메일 작성 열기 ACTION_SEND len=" + text.length)
                    true
                } catch (e2: Exception) {
                    Log.w(TAG, "v256 오류 로그 메일 열기 실패: ${e2.message}")
                    false
                }
            }
        }

        @JavascriptInterface
        fun openExternalUrl(url: String): Boolean {
            val u = try {
                Uri.parse(url)
            } catch (e: Exception) {
                return false
            }
            val scheme = (u.scheme ?: "").lowercase(Locale.ROOT)
            if (scheme != "http" && scheme != "https" && scheme != "mailto" &&
                scheme != "tel" && scheme != "geo" && scheme != "intent" && scheme != "sms"
            ) return false
            // v293: intent:// 는 Intent.parseUri 로 해석해서 연다 (ACTION_VIEW + Uri 는 intent 스킴을 열지 못한다)
            if (scheme == "intent") return openIntentScheme(url)
            return try {
                val i = Intent(Intent.ACTION_VIEW, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                // v186: resolveActivity 는 참고만 한다 — null 이어도 그대로 열어 본다 (가시성 때문에 null 이 온다)
                val can = try {
                    i.resolveActivity(packageManager) != null
                } catch (e: Exception) {
                    true
                }
                if (!can) Log.w(TAG, "외부 링크 resolveActivity null — 그래도 열어 본다: $u")
                // v224 📲 앱 링크(카카오 T·Grab·Uber·PayPay 등 회사 홈페이지)는 앱 또는 Google Play 설치 화면으로
                val v224Pkg = v224AppPackageForUrl(u)
                if (v224Pkg != null) {
                    ui.post {
                        val r = try { launchAppOrStore(v224Pkg, "") } catch (t: Throwable) { "fail" }
                        Log.i(TAG, "v224 앱/스토어 열기: $v224Pkg ($r) ← $u")
                        // 앱도 스토어도 못 열었을 때만 기존 기본 브라우저로 폴백
                        if (r != "app" && r != "store") openWithInstalledAppFirst(u, i)
                    }
                    return true
                }
                ui.post {
                    // v217 📱 설치된 앱 우선 연결 — 전용 앱이 있으면 앱으로 먼저, 없으면 기존 기본 브라우저로 폴백
                    openWithInstalledAppFirst(u, i)
                }
                true
            } catch (t: Throwable) {
                Log.w(TAG, "외부 링크 열기 예외: ${t.message}")
                false
            }
        }

        /**
         * v224 📲 앱 링크 → 앱 또는 Google Play 설치 화면 (회사 홍보 웹페이지 금지)
         *   준 요청(2026-12-19): "열기하면 구글 앱 다운받기로는 못 들어가?" — 카카오 T 를 열면 kakaocorp.com 이 뜨던 문제
         *   · 앱 패키지가 정해진 회사 홈페이지(카카오 T·Grab·Uber·Bolt·PayPay 등)는 launchAppOrStore(pkg) 로
         *     깔려 있으면 앱을, 없으면 Google Play 설치 페이지(https://play.google.com/store/apps/details?id=pkg)를 연다.
         *   · 지도 길찾기·검색·예약 사이트처럼 웹 자체가 목적인 링크는 이 명단에 없으니 그대로 기본 브라우저로 연다.
         */
        private val v224AppHosts: List<Pair<String, String>> = listOf(
            "kakaocorp.com" to "com.kakao.taxi",
            "kakaomobility.com" to "com.kakao.taxi",
            "kakaopay.com" to "com.kakaopay.app",
            "grab.com" to "com.grabtaxi.passenger",
            "bolt.eu" to "ee.mtakso.client",
            "uber.com" to "com.ubercab",
            "lyft.com" to "com.lyft.android",
            "didiglobal.com" to "com.didiglobal.passenger",
            "go.mo-t.com" to "com.dena.automotive.taxibell",
            "travel-wallet.com" to "com.travelwallet",
            "jreast.co.jp" to "jp.co.jreast.suica",
            "paypay.ne.jp" to "jp.ne.paypay.android.app",
            "glninternational.com" to "com.hanapass.gln",
            "samsung.com" to "com.samsung.android.spay",
            "wallet.google.com" to "com.google.android.apps.walletnfcrel"
        )

        /** v224: 이 URL 이 어느 앱의 회사 홈페이지인지 (없으면 null) */
        private fun v224AppPackageForUrl(u: Uri): String? {
            val host = (u.host ?: "").lowercase(Locale.ROOT)
            if (host.isEmpty()) return null
            for ((h, pkg) in v224AppHosts) {
                if (host == h || host.endsWith("." + h)) {
                    // samsung.com 은 삼성페이 페이지만 (다른 삼성 페이지는 웹 그대로)
                    if (h == "samsung.com" && !(u.path ?: "").startsWith("/sec/samsung-pay")) continue
                    return pkg
                }
            }
            return null
        }

        /** v217: 흔한 브라우저 앱 패키지인지 (API 24~29 에서 전용 앱을 고를 때 건너뛴다) */
        private fun isBrowserPackage(pkg: String): Boolean {
            val p = pkg.lowercase(Locale.ROOT)
            if (p in setOf(
                    "com.android.chrome", "com.chrome.beta", "com.chrome.dev", "com.chrome.canary",
                    "org.mozilla.firefox", "org.mozilla.firefox_beta", "com.microsoft.emmx",
                    "com.opera.browser", "com.opera.mini.native", "com.brave.browser",
                    "com.sec.android.app.sbrowser", "com.samsung.android.sbrowser", "com.android.browser",
                    "com.duckduckgo.mobile.android", "com.vivaldi.browser", "com.yandex.browser",
                    "com.kiwibrowser.browser", "com.ecosia.android", "com.google.android.googlequicksearchbox",
                    "com.android.webview", "com.google.android.webview"
                )) return true
            return p.contains("browser") || p.contains("chrome") || p.contains("firefox") || p.contains("samsung.android.sbrowser")
        }

        /** v217: 기본 브라우저 패키지 (API 24~29 폴백 판별용) */
        private fun defaultBrowserPackage(): String? {
            return try {
                val probe = Intent(Intent.ACTION_VIEW, Uri.parse("https://example.com")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                probe.resolveActivity(packageManager)?.packageName
            } catch (e: Exception) { null }
        }

        /**
         * v217 📱 설치된 앱 우선 연결 + 기본 브라우저 폴백.
         *   http/https: API 30+ 는 FLAG_ACTIVITY_REQUIRE_NON_BROWSER 로 브라우저 외 전용 앱을 먼저 시도,
         *   API 24~29 는 PackageManager 로 브라우저 외 처리 앱을 찾아 그 앱으로 먼저 실행한다.
         *   전용 앱이 없거나 실패하면(ActivityNotFoundException) 기존 기본 브라우저 Intent(i)로 연다.
         */
        private fun openWithInstalledAppFirst(u: Uri, i: Intent) {
            val scheme = (u.scheme ?: "").lowercase(Locale.ROOT)
            if (scheme == "http" || scheme == "https") {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                    try {
                        val appOnly = Intent(Intent.ACTION_VIEW, u)
                            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                            .addFlags(Intent.FLAG_ACTIVITY_REQUIRE_NON_BROWSER)
                        startActivity(appOnly)
                        Log.i(TAG, "설치된 앱으로 열기(FLAG_ACTIVITY_REQUIRE_NON_BROWSER): $u")
                        return
                    } catch (t: ActivityNotFoundException) {
                        Log.d(TAG, "전용 앱 없음 — 기본 브라우저로 폴백: $u")
                    } catch (t: Exception) {
                        Log.d(TAG, "전용 앱 실행 실패 — 기본 브라우저로 폴백: ${t.message}")
                    }
                } else {
                    try {
                        val defBrowser = defaultBrowserPackage()
                        val cands = packageManager.queryIntentActivities(i, PackageManager.MATCH_DEFAULT_ONLY)
                        for (ri in cands) {
                            val pkg = ri.activityInfo?.packageName ?: continue
                            if (pkg == defBrowser || isBrowserPackage(pkg)) continue
                            val direct = Intent(Intent.ACTION_VIEW, u)
                                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                                .setPackage(pkg)
                            startActivity(direct)
                            Log.i(TAG, "설치된 전용 앱으로 열기: $pkg $u")
                            return
                        }
                    } catch (t: Exception) {
                        Log.d(TAG, "전용 앱 검색 실패 — 기본 브라우저로 폴백: ${t.message}")
                    }
                }
            }
            try {
                startActivity(i)
            } catch (t: ActivityNotFoundException) {
                Log.w(TAG, "외부 링크를 열 앱이 없습니다 (${u}): ${t.message}")
                showOpenFailNotice()
                notifyWebOpenFailed(u.toString())
            } catch (t: Exception) {
                Log.w(TAG, "외부 링크 열기 실패 (${u}): ${t.message}")
                notifyWebOpenFailed(u.toString())
            }
        }

        /** v186: 바깥 링크를 열 앱이 없을 때 조용히 시작도 않게 — 짧은 안내 한 줄 */
        private fun showOpenFailNotice() {
            try {
                Toast.makeText(this@MainActivity, getString(R.string.open_link_fail), Toast.LENGTH_LONG).show()
            } catch (e: Exception) {
                Log.w(TAG, "열기 안내를 띄우지 못했습니다: ${e.message}")
            }
        }

        /** v186: 페이지에도 알려 준다 (window.jbOpenFail) — 페이지가 지도·수다방 안내로 대체한다 */
        private fun notifyWebOpenFailed(url: String) {
            val js = try {
                "try{if(window.jbOpenFail)window.jbOpenFail(" + JSONObject.quote(url) + ")}catch(e){}"
            } catch (e: Exception) {
                return
            }
            try {
                webView.post {
                    try {
                        webView.evaluateJavascript(js, null)
                    } catch (e: Exception) {
                        Log.w(TAG, "jbOpenFail 전달 실패: ${e.message}")
                    }
                }
            } catch (e: Exception) {
                Log.w(TAG, "jbOpenFail 전달 예외: ${e.message}")
            }
        }

        /* ---- v171 🫧 플로팅 대기 아이콘 — 다른 앱 위에 작은 June bee 벌 아이콘 ---- */
        @JavascriptInterface
        fun setFloatingBubbleEnabled(enabled: Boolean): Boolean {
            return try {
                aiPrefs.edit().putBoolean(KEY_FLOATING_BUBBLE, enabled).apply()
                if (!enabled) {
                    FloatingBubbleService.stop(this@MainActivity)
                    return false
                }
                // v185: 사용자가 직접 켰으니 '이번만 껐음' 표시를 풀고 다시 띄운다
                FloatingBubbleService.dismissedForSession = false
                if (!FloatingBubbleService.canDraw(this@MainActivity)) {
                    // SYSTEM_ALERT_WINDOW — 다른 앱 위에 표시 권한이 없다: 설정 화면을 열고,
                    // 사용자가 허용하고 돌아오면 onResume → syncFloatingBubble() 이 서비스를 켠다
                    val i = Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                        Uri.parse("package:$packageName"))
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    startActivity(i)
                    return true
                }
                FloatingBubbleService.start(this@MainActivity)
            } catch (e: Exception) {
                Log.w(TAG, "플로팅 아이콘 설정 실패: ${e.message}")
                false
            }
        }

        @JavascriptInterface
        fun isFloatingBubbleEnabled(): Boolean {
            // v357: 기본값은 꺼짐(false) — 권한이 없는데 '켜짐'으로 보이던 문제를 없앤다
            return try {
                aiPrefs.getBoolean(KEY_FLOATING_BUBBLE, false)
            } catch (e: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun hasFloatingBubblePermission(): Boolean {
            return try {
                FloatingBubbleService.canDraw(this@MainActivity)
            } catch (e: Exception) {
                false
            }
        }

        @JavascriptInterface
        fun isFloatingBubbleRunning(): Boolean {
            return try {
                FloatingBubbleService.isAlive()
            } catch (e: Exception) {
                false
            }
        }

        /* ==== v184 📱 홈 화면 위젯 바로 추가 — 헤더 📱 위젯 버튼 ====
           AppWidgetManager.requestPinAppWidget (Android 8.0+) 로 시스템 '홈 화면에 추가할까요?' 팝업을 띄운다.
           돌려주는 값: "requested" 팝업이 떴다 · "pinned" 이미 놓여 있다 ·
                        "unsupported" 8.0 미만이거나 런처가 지원하지 않는다 · "failed" 예외 */
        @JavascriptInterface
        fun requestPinWidget(): String {
            return try {
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return "unsupported"
                val mgr = AppWidgetManager.getInstance(this@MainActivity)
                if (mgr == null || !mgr.isRequestPinAppWidgetSupported) return "unsupported"
                val provider = ComponentName(this@MainActivity, QuickTranslateWidget::class.java)
                val ids = try { mgr.getAppWidgetIds(provider) } catch (t: Throwable) { null }
                if (ids != null && ids.isNotEmpty()) return "pinned"
                val ok = mgr.requestPinAppWidget(provider, null, null)
                Log.i(TAG, "requestPinWidget -> ${if (ok) "requested" else "failed"}")
                if (ok) "requested" else "failed"
            } catch (t: Throwable) {
                Log.w(TAG, "위젯 추가 실패: ${t.message}")
                "failed"
            }
        }

        /* ==== v355 🚨 가족 SOS 홈 화면 위젯 ====
           · requestPinSosWidget(): AppWidgetManager.requestPinAppWidget (Android 8.0+) 로 SOS 위젯을 홈 화면에 추가
             돌려주는 값: "requested" 팝업이 떴다 · "pinned" 이미 놓여 있다 · "unsupported" 미지원 · "failed" 예외
           · setSosWidget(name1, num1, name2, num2, confirm2tap): 가족·지인 이름·번호 저장 → 위젯 다시 그리기
             119·112·911 등 공공 긴급번호는 저장하지 않고 "blocked" 를 돌려준다
           · getSosWidget(): 저장된 값 JSON · sosWidgetCount(): 홈 화면에 놓인 SOS 위젯 개수 */
        @JavascriptInterface
        fun requestPinSosWidget(): String {
            return try {
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return "unsupported"
                val mgr = AppWidgetManager.getInstance(this@MainActivity)
                if (mgr == null || !mgr.isRequestPinAppWidgetSupported) return "unsupported"
                val provider = ComponentName(this@MainActivity, SosWidgetProvider::class.java)
                val ids = try { mgr.getAppWidgetIds(provider) } catch (t: Throwable) { null }
                if (ids != null && ids.isNotEmpty()) return "pinned"
                val ok = mgr.requestPinAppWidget(provider, null, SosWidgetProvider.pinSuccessPendingIntent(this@MainActivity))
                Log.i(TAG, "requestPinSosWidget -> ${if (ok) "requested" else "failed"}")
                if (ok) "requested" else "failed"
            } catch (t: Throwable) {
                Log.w(TAG, "SOS 위젯 추가 실패: ${t.message}")
                "failed"
            }
        }

        @JavascriptInterface
        fun setSosWidget(name1: String?, num1: String?, name2: String?, num2: String?, confirm2tap: Boolean): String {
            return try {
                SosWidgetProvider.save(this@MainActivity, name1, num1, name2, num2, confirm2tap)
            } catch (t: Throwable) {
                Log.w(TAG, "setSosWidget 실패: ${t.message}")
                "failed"
            }
        }

        @JavascriptInterface
        fun getSosWidget(): String {
            return try { SosWidgetProvider.contactsJson(this@MainActivity) } catch (t: Throwable) { "" }
        }

        @JavascriptInterface
        fun sosWidgetCount(): Int {
            return try { SosWidgetProvider.widgetCount(this@MainActivity) } catch (t: Throwable) { 0 }
        }

        /** 음성인식 대기(무음) 시간을 Whisper 에 맞춘다 (0.5·0.7·1·2초).
         *  v121: 누르고 말하는 동안에는 페이지가 8초(WhisperSpeech.MAX_MS)를 넘겨
         *  손을 뗄 때까지 무음으로 문장이 끝나지 않게 한다 — 그래서 상한을 MAX_MS 로 둔다. */
        @JavascriptInterface
        fun setSilenceMs(ms: Int) {
            whisperSilenceMs = ms.coerceIn(300, WhisperSpeech.MAX_MS)
            // v230: 이어폰 모드에서는 대기속도가 최소 1,450ms 이상으로 넘어가게 보장한다
            WhisperSpeech.silenceEndMs = if (earphoneMode)
                maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong()).coerceAtMost(EARPHONE_MAX_SILENCE_MS).toInt()
            else whisperSilenceMs
        }

        /** v337 ⚡ 대화 중 Deepgram 선연결 유지 — JS(modules/v337-mode-and-keepalive.js)가 대화 활성(자동모드·핸즈프리, 대기 아님)이면 true,
         *  대기 진입 · 모드 종료면 false 를 보낸다. false 면 warm 풀의 WebSocket 을 CloseStream + close 로 즉시 닫는다 (과금 방어) */
        @JavascriptInterface
        fun setDeepgramKeepAlive(on: Boolean): Boolean {
            return try {
                deepgramSpeech?.setKeepAlive(on)
                true
            } catch (t: Throwable) {
                Log.w(TAG, "v337 setDeepgramKeepAlive 실패: ${t.message}")
                false
            }
        }

        /**
         * v177: 자동 대화 모드의 인식기 '띠' 소리 억제.
         *  · true  → 이제부터 인식기를 걸기 직전에 소리 스트림을 잠깐 0 으로 내렸다 되돌린다
         *            (무음 5초마다 인식기가 저절로 다시 걸리며 나던 소리를 지운다)
         *  · false → 바로 원래 음량으로 되돌리고 더 이상 건드리지 않는다 (수동 모드는 예전 그대로)
         */
        @JavascriptInterface
        fun setAutoQuiet(on: Boolean) {
            autoQuiet = on
            // v197: 음량을 내려 두지 않으므로 되돌릴 것도 없다 (미디어 음량 무변경)
        }

        /** 사진 글자 인식 (ML Kit). 결과는 ocr 이벤트로 블록별 글자·좌표 JSON 을 보낸다. */
        @JavascriptInterface
        fun recognizePhoto(dataUrl: String, langHint: String, reqId: String) {
            ui.post { runOcr(dataUrl, langHint, reqId) }
        }

        /** v279 📷 카메라 QR — 사진 속 QR(qr_code) 값을 읽어 'qr' 이벤트로 돌려준다 (http/https 주소 판독용) */
        @JavascriptInterface
        fun scanQr(dataUrl: String?, reqId: String?) {
            val d = dataUrl ?: ""
            val r = reqId ?: ""
            ui.post { runQrScan(d, r) }
        }

        /**
         *  v123: 🤖 AI 도우미의 🖼️ 앨범 — 갤럭시 기본 갤러리 같은 앨범 앱을 열어 사진을 고르게 한다.
         *  고른 사진은 dataUrl(JPEG base64) + 사진에 찍힌 EXIF GPS(lat·lon) 으로 'album' 이벤트에 담아 보낸다.
         *  위치가 없는 사진·권한 거부·사진 읽기 실패는 조용히 ok=false 로만 알린다 (위치 없이 설명은 계속).
         */
        @JavascriptInterface
        fun pickAlbum(): Boolean {
            ui.post {
                if (!startAlbumPick()) emit("album", "ok" to false)
            }
            return true
        }

        /** 한 언어의 기기 안 번역 언어팩(약 30MB)을 받는다. 끝나면 'model' 이벤트로 알린다. */
        @JavascriptInterface
        fun downloadModel(langCode: String) {
            // v301: zh-CN·zh-TW → zh 정규화 (ML Kit 에는 zh 만 있다)
            val code = mlkitLangCode(langCode)
            if (code == null) {
                emit("model", "state" to "failed", "lang" to langCode, "message" to "unsupported")
                return
            }
            ui.post { ensurePack(code, true) }
        }

        /**
         *  📥 오프라인팩 설치 상태: 번역팩(ML Kit) · Whisper(음성인식) · TTS(음성읽기).
         *  결과는 pack{reqId, lang, translate, whisper, tts} 이벤트로 돌려준다.
         */
        @JavascriptInterface
        fun checkPackStatus(langCode: String?, reqId: String?) {
            val lang = (langCode ?: "").trim().ifEmpty { "en" }
            val req = reqId ?: ""
            ui.post {
                val whisper = try {
                    when {
                        !WhisperEngine.available(this@MainActivity) -> "unsupported"
                        WhisperEngine.hasModel(this@MainActivity) -> "ready"
                        else -> "missing"
                    }
                } catch (t: Throwable) { "unknown" }
                val ttsState = ttsStateFor(lang)
                fun reply(tr: String, err: String? = null) {
                    emit(
                        "pack",
                        "reqId" to req, "lang" to lang,
                        "translate" to tr, "whisper" to whisper, "tts" to ttsState,
                        "error" to err
                    )
                }
                // v301: ML Kit 모델 코드로 정규화 — zh-CN/zh-TW → zh · 미지원 언어는 "unsupported"
                val modelCode = mlkitLangCode(lang)
                if (modelCode == null) {
                    reply("unsupported")
                    return@post
                }
                try {
                    val model = TranslateRemoteModel.Builder(modelCode).build()
                    RemoteModelManager.getInstance().isModelDownloaded(model)
                        .addOnSuccessListener { ok -> reply(if (ok) "ready" else "missing") }
                        .addOnFailureListener { e -> reply("unknown", e.message ?: "failed") }
                } catch (t: Throwable) {
                    Log.w(TAG, "팩 상태 확인 실패: ${t.message}")
                    reply("unknown", t.message ?: "failed")
                }
            }
        }

        /** 그 언어의 음성읽기(TTS) 데이터가 준비되었는지 (v308: 지역 코드·speak 태그 기준) */
        private fun ttsStateFor(lang: String): String {
            val t = tts ?: return "missing"
            return try {
                val tag = (lang ?: "").trim().replace('_', '-')
                val low = tag.lowercase(Locale.ROOT)
                val loc = when {
                    low == "zh" || low == "zh-cn" || low == "zh-hans" -> Locale.SIMPLIFIED_CHINESE
                    low == "zh-tw" || low == "zh-hk" || low == "zh-hant" || low == "zh-mo" -> Locale.TRADITIONAL_CHINESE
                    low == "tl" || low == "fil" || low.startsWith("fil-") -> Locale("fil", "PH")
                    low == "pt" || low == "pt-pt" -> Locale("pt", "PT")
                    low == "pt-br" -> Locale("pt", "BR")
                    low == "jw" || low == "jv" || low == "jv-id" -> Locale("jv", "ID")
                    low == "no" || low == "nb" || low == "nn" || low == "nb-no" -> Locale("nb", "NO")
                    low == "he" || low == "iw" -> Locale("he", "IL")
                    low == "id" || low == "in" -> Locale("id", "ID")
                    else -> {
                        val p = tag.split("-")
                        if (p.size >= 2) Locale(p[0], p[1]) else Locale(p[0])
                    }
                }
                when (t.isLanguageAvailable(loc)) {
                    TextToSpeech.LANG_AVAILABLE,
                    TextToSpeech.LANG_COUNTRY_AVAILABLE,
                    TextToSpeech.LANG_COUNTRY_VAR_AVAILABLE -> if (ttsReady) "ready" else "missing"
                    TextToSpeech.LANG_MISSING_DATA -> "missing_data"
                    else -> "missing"
                }
            } catch (e: Exception) {
                "missing"
            }
        }

        /** 지금 번역 방향에 필요한 언어팩 두 개를 미리 받아 둔다 (이미 받았으면 조용히 넘어간다). */
        @JavascriptInterface
        fun prepareModel(from: String, to: String) {
            val src = mlkitLangCode(from)
            val tgt = mlkitLangCode(to)
            ui.post {
                if (src != null) ensurePack(src, false)
                if (tgt != null && tgt != src) ensurePack(tgt, false)
            }
        }

        /** 구글 오프라인 음성인식 팩을 받을 수 있는 설정 화면을 연다. */
        @JavascriptInterface
        fun openOfflineSpeechSettings() {
            ui.post {
                val list = listOf(
                    Intent("com.google.android.voicesearch.VOICE_SEARCH_SETTINGS"),
                    Intent(Settings.ACTION_VOICE_INPUT_SETTINGS),
                    Intent(Settings.ACTION_INPUT_METHOD_SETTINGS),
                    Intent(Settings.ACTION_SETTINGS)
                )
                openFirst(list, "speech")
            }
        }

        /** 기기 안 읽어 주기(TTS) 음성 팩을 설치하는 화면을 연다. */
        @JavascriptInterface
        fun openTtsInstall() {
            ui.post {
                val list = listOf(
                    Intent(TextToSpeech.Engine.ACTION_INSTALL_TTS_DATA),
                    Intent("com.android.settings.TTS_SETTINGS"),
                    Intent("com.android.settings.TTS_SETTINGS").setPackage("com.android.settings"),
                    Intent(Settings.ACTION_SETTINGS)
                )
                openFirst(list, "tts")
            }
        }

        /** 기기 안 번역. 성공하면 tr{reqId,text}, 실패하면 tr{reqId,error} 를 page 로 보낸다. */
        @JavascriptInterface
        fun translate(text: String, from: String, to: String, reqId: String) {
            val src = mlkitLangCode(from)
            val tgt = mlkitLangCode(to)
            if (src == null || tgt == null) {
                emit("tr", "reqId" to reqId, "error" to "unsupported")
                return
            }
            if (src == tgt) {
                emit("tr", "reqId" to reqId, "text" to text)
                return
            }
            ui.post { runTranslate(text, src, tgt, reqId) }
        }

        /**
         * 읽어 주기. 시작하면 utteranceId 를 돌려주고, 끝나면 ttsDone/ttsError 로 알린다.
         * v148: duck=true 면 여행 비서 AI 설명 — 읽는 동안만 배경 음악을 살짝 숙인다(AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK).
         */
        @JavascriptInterface
        fun speak(text: String, langTag: String, duck: Boolean): String {
            val id = "u" + uttSeq.incrementAndGet()
            val stopAt = speakStopSeq.get()
            // v177: 줄을 서는 순간부터 '읽는 중'이다 — 그사이 마이크를 열려는 요청은 미룬다
            ttsBusy = true
            // v332 🔇 읽는 동안·직후 꼬리 구간에는 PCM 을 Deepgram 으로 보내지 않는다
            try { deepgramSpeech?.setTtsSuppress(true) } catch (e: Exception) { }
            // v180: 이 문장을 '에코 후보'로 기록해 둔다 — 읽기가 끝난 뒤 6초(v198) 안에 같은 말이
            //   마이크로 되돌아오면 번역하지 않고 버린다 ("집에 가고 싶어요" 무한 재번역 차단)
            ttsEchoText = ttsEchoNorm(text)
            ttsEchoAt = 0L
            ui.post {
                // 줄 서는 동안 멈추기를 눌렀으면 이번 읽기는 시작하지 않는다 (멈췄는데 다시 나오는 일 방지)
                if (speakStopSeq.get() != stopAt) { endTtsSession(); try { emit("ttsDone", "id" to id) } catch (t: Throwable) { }; return@post }
                if (earphoneMode) {
                    // v232 🎧 이어폰 모드 — SCO 를 쓰지 않으므로 A2DP 대기 없이 바로 고음질 스테레오로 읽는다
                    doSpeak(text, langTag, id, duck)
                } else {
                    doSpeak(text, langTag, id, duck)
                }
            }
            return id
        }

        @JavascriptInterface
        fun stopSpeaking() {
            speakStopSeq.incrementAndGet()
            ttsBusy = false
            ttsEndedAt = SystemClock.uptimeMillis()
            ttsEchoAt = ttsEndedAt          // v180: 손으로 끊어도 그 문장은 잠깐 에코 후보로 남는다
            try { deepgramSpeech?.setTtsSuppress(false, EARPHONE_TTS_ECHO_TAIL_MS) } catch (e: Exception) { }   // v332 꼬리 가드
            ui.post {
                try {
                    tts?.stop()
                } catch (e: Exception) {
                    // 무시
                }
                stopStereoPlayback()        // v221: 스테레오 AudioTrack 재생도 함께 멈춘다
                abandonDuckFocus()          // v148: 읽기를 멈추면 배경 음악 음량도 바로 되돌린다
            }
        }

        /* ==== v221 🎧 이어폰 모드 PRO · 스테레오 L/R 출력 · 🚨 음성 SOS 사이렌 ====
           · setEarphoneMode(on, optsJson) — {noise, out:'both'|'split', monitor} 를 받아
             EarphoneForegroundService(마이크 포그라운드 + PARTIAL_WAKE_LOCK) 시작/종료,
             DeepgramSpeech 에 이어폰 모드(소음 억제·소음 게이트·language=multi)를 넘긴다
           · speakStereo(text, lang, leftVol, rightVol) — TTS synthesizeToFile → WAV → AudioTrack
             setStereoVolume 으로 좌우 볼륨을 따로 재생 (실패하면 일반 TTS 로 폴백)
           · startSosSiren() / stopSosSiren() / isSosSirenOn() — 최대 볼륨 고음 SOS 사이렌 반복 */
        @JavascriptInterface
        fun setEarphoneMode(on: Boolean, optsJson: String): Boolean {
            return try {
                var noise = true
                var out = "both"
                var monitor = true
                try {
                    val o = org.json.JSONObject(if (optsJson.isNullOrBlank()) "{}" else optsJson)
                    noise = o.optBoolean("noise", true)
                    out = o.optString("out", "both")
                    if (out != "split") out = "both"
                    monitor = o.optBoolean("monitor", true)
                    // v226: 이어폰 모드에서 동시에 들을 두 언어(sl·tl)
                    val sl = o.optString("sl", "").trim()
                    val tl = o.optString("tl", "").trim()
                    if (sl.isNotEmpty()) earphoneSl = sl
                    if (tl.isNotEmpty()) earphoneTl = tl
                } catch (t: Throwable) {
                    Log.w(TAG, "setEarphoneMode opts: ${t.message}")
                }
                earphoneMode = on
                earphoneNoise = noise
                earphoneOutMode = out
                earphoneMonitor = monitor
                cancelEarphoneWatchdog()
                if (!on) try { stopEarCue() } catch (t: Throwable) { }
                // v237 📞 통화 감시 — 이어폰 모드가 켜진 동안만 폴링하고, 끄면 일시정지 상태도 초기화한다
                earphonePausedByCall = false
                earCallStableSince = 0L
                if (on) startEarphoneCallWatch() else stopEarphoneCallWatch()
                // v243 📴 화면 꺼짐 펄스 — 이어폰 모드가 켜진 동안 1.5초마다 window.jb243EarPulse()
                if (on) startEarphonePulse() else stopEarphonePulse()
                // v232 🎧 이어폰 모드는 SCO 를 아예 쓰지 않는다 — 혹시 남아 있는 SCO 라우팅을 즉시 풀어 A2DP 스테레오로 되돌린다
                // v241: 🎧 이어폰 마이크로 듣기(테스트)가 켜져 있는 동안에는 듣던 SCO 라우팅을 끊지 않는다 (설정을 바꿀 때마다 듣기가 끊기던 문제)
                if (on) ui.post { try { if (!earphoneBtMicTest) releaseBluetoothMic(force = true) } catch (t: Throwable) { } }
                /* v247 🎧 이어폰 모드를 끄면 유지하던 SCO 세션도 반드시 푼다 (force) */
                /* v250 🎧 이어폰 모드를 끄면 남은 SCO 관련 플래그(2분 폴백 타이머·cold start)도 모두 초기화한다 —
                   다시 켰을 때 앱을 재시작하지 않아도 이어폰 마이크가 바로 살아나게 */
                if (!on) {
                    scoBlockedUntil = 0L
                    btColdStart = false
                    earphonePausedByCall = false
                    earCallStableSince = 0L
                    ui.post { try { releaseBluetoothMic(force = true) } catch (t: Throwable) { } }
                }
                try {
                    val ds = deepgramSpeech ?: DeepgramSpeech(this@MainActivity).also { deepgramSpeech = it }
                    ds.setEarphoneMode(on, on && noise)
                    ds.setEarphoneLangs(earphoneSl, earphoneTl)
                    /* v326 🎛️ 테스트 튜닝값(기본 1.0x · -56dB · 게이트 ON · 1,300ms)을 넘긴다 (SCO 주머니 모드는 DeepgramSpeech 고정값) */
                    ds.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs)
                } catch (t: Throwable) {
                    Log.w(TAG, "deepgram earphone 설정 실패: ${t.message}")
                }
                if (on) {
                    EarphoneForegroundService.start(this@MainActivity)
                } else {
                    EarphoneForegroundService.stop(this@MainActivity)
                    try { deepgramSpeech?.cancel() } catch (t: Throwable) { }
                    stopStereoPlayback()
                }
                Log.i(TAG, "setEarphoneMode on=$on noise=$noise out=$out monitor=$monitor sl=$earphoneSl tl=$earphoneTl")
                true
            } catch (t: Throwable) {
                Log.w(TAG, "setEarphoneMode 실패: ${t.message}")
                false
            }
        }

        /**
         * v226: 이어폰 모드에서 동시에 들을 두 언어를 넘긴다 (예: ko, en).
         *   DeepgramSpeech 가 이 둘로 별도 WebSocket 스트림 2개를 열어 같은 PCM 을 양쪽에 보내고,
         *   상호 배타적 문자 스크립트(한글 vs 라틴 등) 또는 더 높은 confidence 결과만 채택한다.
         */
        @JavascriptInterface
        fun setEarphoneLangs(sl: String?, tl: String?): Boolean {
            return try {
                earphoneSl = (sl ?: "").trim()
                earphoneTl = (tl ?: "").trim()
                try { deepgramSpeech?.setEarphoneLangs(earphoneSl, earphoneTl) } catch (t: Throwable) { }
                Log.i(TAG, "setEarphoneLangs sl=$earphoneSl tl=$earphoneTl")
                true
            } catch (t: Throwable) {
                Log.w(TAG, "setEarphoneLangs 실패: ${t.message}")
                false
            }
        }

        /**
         * v237 이어폰 모드·자동 대화 테스트 튜닝값 — v326: 테스트 슬라이더 복원(modules/v326-tune-panel.js) · 자동 대화(폰 마이크) 게이트·증폭에도 함께 쓴다
         *   gain 1.0~3.5 (기본 1.0) · gateOn · floorDb -56~-26 (기본 -56) · endpointMs 700~2000 (범위 밖은 잘라 저장)
         *   · 👖 주머니 모드(이어폰 마이크 SCO)는 DeepgramSpeech 의 SCO_FIXED_* 고정값을 따로 쓴다
         */
        @JavascriptInterface
        fun setEarphoneTune(gain: Double, gateOn: Boolean, floorDb: Double, endpointMs: Int): Boolean {
            return try {
                earTuneGain = gain.coerceIn(1.0, 3.5)
                earTuneGateOn = gateOn
                earTuneFloorDb = floorDb.coerceIn(-56.0, -26.0)
                earTuneEndpointMs = endpointMs.coerceIn(700, 2000)
                try { deepgramSpeech?.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs) } catch (t: Throwable) { }
                Log.i(TAG, "setEarphoneTune gain=$earTuneGain gateOn=$earTuneGateOn floorDb=$earTuneFloorDb endpointMs=$earTuneEndpointMs")
                true
            } catch (t: Throwable) {
                Log.w(TAG, "setEarphoneTune 실패: ${t.message}")
                false
            }
        }

        /**
         * v239 🎧 이어폰 마이크로 듣기 (테스트 · 기본 OFF) — 블루투스 이어폰 마이크(SCO) 경로를 이어폰 모드에서만 되살린다
         *   · 수동·🔒 켜놓기·자동 대화 모드는 v235 그대로 폰 본체 마이크만 쓴다
         *   · 끄면 남아 있는 SCO 라우팅을 바로 푼다
         */
        @JavascriptInterface
        fun setEarphoneBtMic(on: Boolean): Boolean {
            return try {
                val was = earphoneBtMicTest
                earphoneBtMicTest = on
                if (on) {
                    scoBlockedUntil = 0L          // v241: 다시 켜면 이어폰 마이크(SCO)부터 다시 시도
                    /* v250 🎧 OFF→ON 으로 다시 켰을 때 — 예전 SCO 라우팅에 남은 상태를 깨끗이 풀고
                       다음 듣기 턴이 처음부터 새로 SCO 를 열게 한다 (켜져 있을 때 다시 불러도 끊지 않는다) */
                    if (!was) {
                        btColdStart = false
                        btSessionActive = false
                        WhisperSpeech.bluetoothMic = false
                        try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }
                        ui.post { try { releaseBluetoothMic(force = true) } catch (t: Throwable) { } }
                    }
                }
                try { deepgramSpeech?.setEarphoneBtMicTest(on) } catch (t: Throwable) { }
                if (!on) {
                    /* v250 🎧 껐을 때 — 2분 폴백 타이머·cold start 표시도 함께 지워 다시 켰을 때 막히지 않게 */
                    scoBlockedUntil = 0L
                    btColdStart = false
                    try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }   /* v336: SCO 라우팅 성공 플래그 함께 끔 */
                    ui.post {
                        try { releaseBluetoothMic(force = true) } catch (t: Throwable) { }
                        /* v336 👖 주머니 → 📱 일반 전환 — 듣던 중이면 SCO 스트림을 닫아 JS 가 폰 마이크로 바로 다시 듣는다 */
                        try {
                            if (srActive && earphoneMode && !autoStereoNoSco) {
                                val dgOn = try { deepgramSpeech?.isRunning == true } catch (t: Throwable) { false }
                                val whOn = try { speech?.isRunning == true } catch (t: Throwable) { false }
                                if (dgOn) deepgramSpeech?.cancel()
                                if (whOn) speech?.cancel()
                            }
                        } catch (t: Throwable) { }
                    }
                }
                Log.i(TAG, "setEarphoneBtMicTest on=$on (was=$was)")
                true
            } catch (t: Throwable) {
                Log.w(TAG, "setEarphoneBtMic 실패: ${t.message}")
                false
            }
        }

        /** v243 📵 이어폰 마이크만 사용 (기본 OFF)
         *  · ON  → DeepgramSpeech 가 SCO 3초 무음이어도 폰 본체 마이크로 넘어가지 않는다 (주머니 모드에서 폰 마이크 입력 차단)
         *  · OFF → v242 그대로: 3초 무음이면 폰 마이크로 자동 전환 */
        @JavascriptInterface
        fun setEarphoneBtOnly(on: Boolean): Boolean {
            return try {
                earphoneBtOnly = on
                /* v250 🎧 껐다 켜도 SCO 폴백 타이머(2분)·cold start 에 막히지 않게 함께 초기화한다 */
                scoBlockedUntil = 0L
                btColdStart = false
                try { deepgramSpeech?.setEarphoneBtOnly(on) } catch (t: Throwable) { }
                Log.i(TAG, "setEarphoneBtOnly on=$on")
                true
            } catch (t: Throwable) {
                Log.w(TAG, "setEarphoneBtOnly 실패: ${t.message}")
                false
            }
        }

        /** v254 🔔 자동 대화 + 블루투스 헤드셋 차례 알림음 — 블루투스 이어폰·헤드셋이 연결돼 있는지 (A2DP·SCO·BLE 출력 또는 SCO 입력) */
        @JavascriptInterface
        fun isBluetoothHeadphoneOn(): Boolean {
            return try {
                if (!bluetoothEnabled()) return false
                val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
                if (hasBluetoothCommDevice(am)) return true
                val outs = am.getDevices(AudioManager.GET_DEVICES_OUTPUTS)
                outs.any {
                    it.type == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP ||
                        it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                        (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && it.type == AudioDeviceInfo.TYPE_BLE_HEADSET) ||
                        (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && it.type == AudioDeviceInfo.TYPE_BLE_SPEAKER)
                }
            } catch (t: Throwable) { false }
        }

        /** v248 🔒 켜놓기 모드로 듣는 중인지 — JS startListen 이 켜놓기일 때만 true, 그 밖(누르고 말하기·자동 대화)은 false 로 알려 준다 */
        @JavascriptInterface
        fun setKeepListen(on: Boolean): Boolean {
            keepListenActive = on
            Log.i(TAG, "v248 켜놓기 듣기 모드 on=$on")
            return true
        }

        /** v248 🔒 켜놓기 전용 대기시간 (테스트) — 500~2,500ms · 저장은 JS(localStorage)가 하고 앱에는 값만 넘긴다 */
        @JavascriptInterface
        fun setKeepSilenceMs(ms: Int): Boolean {
            keepSilenceMs = ms.coerceIn(500, 2500)
            Log.i(TAG, "v248 켜놓기 전용 대기시간(테스트) = ${keepSilenceMs}ms")
            return true
        }

        /**
         * v286 ✨ AI 튜터 음성인식 — DeepgramSpeech 연결 (v284 지연 연결·무음 대기 과금 0원).
         *   · on=true 이면 다음 startListenNow 부터 Deepgram 을 먼저 쓰고, 말 끝 대기(silence)를 1.3~1.5초로 둔다
         *   · 키가 없거나 오프라인이면 기존 startListenNow 폴백(SpeechRecognizer) 이 그대로 동작한다
         */
        @JavascriptInterface
        fun setTutorListen(on: Boolean, silenceMs: Int): Boolean {
            tutorListenActive = on
            tutorSilenceMs = if (on) silenceMs.coerceIn(1300, 1500) else 1400
            Log.i(TAG, "v286 AI 튜터 듣기 on=$on silence=${tutorSilenceMs}ms")
            return true
        }

        @JavascriptInterface
        fun isTutorListen(): Boolean = tutorListenActive

        /** v306 🎤 AI 튜터 기본 음성인식 — true 면 Deepgram(유료) 우선 경로를 건너뛰고 폰 내장 SpeechRecognizer 로 듣는다 */
        @JavascriptInterface
        fun setTutorBasic(on: Boolean): Boolean {
            tutorBasicActive = on
            Log.i(TAG, "v306 AI 튜터 기본 음성인식 on=$on")
            return true
        }

        @JavascriptInterface
        fun isTutorBasic(): Boolean = tutorBasicActive

        /** v379 ⑤ 🐝 BeeChat 음성 타이핑 — true 면 유료 Deepgram/Soniox 를 건너뛰고 0원 기기 SpeechRecognizer 로만 듣는다 */
        @JavascriptInterface
        fun setBeechatVoiceBasic(on: Boolean): Boolean {
            beechatVoiceBasic = on
            Log.i(TAG, "v379 BeeChat 음성 기본 인식 on=$on")
            return true
        }

        @JavascriptInterface
        fun isBeechatVoiceBasic(): Boolean = beechatVoiceBasic

        @JavascriptInterface
        fun isEarphoneMode(): Boolean = earphoneMode

        /* ==== v243 🔋 배터리 절전 제외 — 화면이 꺼진 뒤 삼성 배터리 최적화·잠자는 앱이 June bee 를 재우지 않게 ====
           · openBatteryOptimizationSettings() — 시스템 '배터리 최적화 제외(절전 제외)' 앱 목록을 연다
             (ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS · 실패하면 이 앱 상세 설정으로 대체)
           · isIgnoringBatteryOptimizations() — 지금 이 앱이 절전 제외됐는지 (PowerManager · Android 6.0+)
             화면 #v243BattState 가 이 값으로 '지금: 절전 제외됨 ✅ / 최적화됨 — 눌러서 바꾸기' 를 그린다 */
        @JavascriptInterface
        fun openBatteryOptimizationSettings(): Boolean {
            return try {
                val i = Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(i)
                Log.i(TAG, "v243 🔋 배터리 절전 제외 설정 열기")
                true
            } catch (t: Throwable) {
                Log.w(TAG, "v243 배터리 최적화 목록 열기 실패 → 앱 상세 설정: ${t.message}")
                try {
                    val i = Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName"))
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    startActivity(i)
                    true
                } catch (t2: Throwable) {
                    Log.w(TAG, "v243 앱 상세 설정도 열기 실패: ${t2.message}")
                    false
                }
            }
        }

        @JavascriptInterface
        fun isIgnoringBatteryOptimizations(): Boolean {
            return try {
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return true
                val pm = getSystemService(Context.POWER_SERVICE) as? PowerManager
                pm?.isIgnoringBatteryOptimizations(packageName) ?: false
            } catch (t: Throwable) {
                Log.w(TAG, "v243 배터리 최적화 상태 확인 실패: ${t.message}")
                false
            }
        }

        /* v263 🔋 배터리 절전 제외 — 시스템 '배터리 최적화에서 제외' 확인 창을 바로 띄운다 (목록 화면이 아니라 이 앱에 대한 허용 창)
           · ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS + REQUEST_IGNORE_BATTERY_OPTIMIZATIONS 권한(Manifest 선언)
           · 이미 제외돼 있으면 true · 창을 못 띄우면 기존 openBatteryOptimizationSettings() 목록으로 대체 */
        @JavascriptInterface
        fun requestBatteryExemption(): Boolean {
            return try {
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return true
                val pm = getSystemService(Context.POWER_SERVICE) as? PowerManager
                if (pm != null && pm.isIgnoringBatteryOptimizations(packageName)) return true
                val i = Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, Uri.parse("package:$packageName"))
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(i)
                Log.i(TAG, "v263 🔋 배터리 절전 제외 확인 창 요청")
                true
            } catch (t: Throwable) {
                Log.w(TAG, "v263 배터리 제외 확인 창 실패 → 설정 목록으로 대체: ${t.message}")
                try { openBatteryOptimizationSettings() } catch (t2: Throwable) { false }
            }
        }

        /* ==== v232 🎧 🎓 유튜브 학습 — 노스피커 내부 오디오 캡처(Android 10+ MediaProjection + AudioPlaybackCapture)
           · v262: 개인 Gemini 키 필수 (Deepgram 등 유료 API 는 부르지 않고, Whisper 폴백도 없다 · PRO·체험 예외 없음)
           · startYtAudioCapture(lang) → "asking" | "unsupported" | "error" | "denied" | "key_required"
               1) RECORD_AUDIO 런타임 권한(없으면 REQ_YT_AUDIO_PERM) → 2) 화면/오디오 캡처 동의(REQ_YT_CAPTURE)
               → 3) YoutubeAudioCaptureService(mediaProjection FGS) 시작 → 페이지에 window.jb232YtAudioEvent('started') */
        @JavascriptInterface
        fun startYtAudioCapture(lang: String?, gemKey: String?, toLang: String?): String {
            return try {
                if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) return "unsupported"
                ytCaptureLang = (lang ?: "auto").trim().ifBlank { "auto" }
                ytCaptureToLang = (toLang ?: "").trim()
                ytCaptureGemKey = (gemKey ?: "").trim()
                // v236: 키를 페이지가 안 넘겼으면 기기에 저장된 개인 Gemini 키(gemini_key_v1 · ai_key_gemini)를 쓴다
                if (ytCaptureGemKey.isBlank()) {
                    ytCaptureGemKey = try {
                        (aiPrefs.getString("gemini_key_v1", "") ?: "").trim().ifBlank { (aiPrefs.getString("ai_key_gemini", "") ?: "").trim() }
                    } catch (t0: Throwable) { "" }
                }
                // v262: 유튜브 학습은 개인 Gemini 키 필수 — PRO·무료 체험 여부와 무관하게 예외 없음 (Whisper 폴백 없음)
                if (ytCaptureGemKey.isBlank()) {
                    Log.w(TAG, "v262 개인 Gemini 키 없음 — startYtAudioCapture 중단 (GEMINI_KEY_REQUIRED)")
                    dispatchYtAudioEvent(YoutubeAudioCaptureService.EVENT_KEY_REQUIRED, YoutubeAudioCaptureService.GEMINI_KEY_REQUIRED)
                    return "key_required"
                }
                ui.post {
                    try {
                        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), REQ_YT_AUDIO_PERM)
                        } else {
                            launchYtProjectionConsent()
                        }
                    } catch (t: Throwable) {
                        Log.w(TAG, "v232 캡처 시작 처리 실패: ${t.message}")
                        dispatchYtAudioEvent("error", "act-exc:" + t.javaClass.simpleName)
                    }
                }
                "asking"
            } catch (t: Throwable) {
                /* v244: 이 catch 가 곧 JS 의 「· E12」 — 왜 'error' 를 돌려줬는지(어느 클래스의 예외인지) 남긴다 */
                Log.w(TAG, "startYtAudioCapture 실패: ${t.message}")
                Log.w(TAG, "v244 startYtAudioCapture → error (E12) ${t.javaClass.simpleName}: ${t.message}")
                dispatchYtAudioEvent("error", "act-exc:" + t.javaClass.simpleName)
                "error"
            }
        }

        /** v236: 캡처 중에 영상 언어 · 번역 언어 · 개인 Gemini 키가 바뀌면 서비스에 바로 반영 */
        @JavascriptInterface
        fun setYtAudioOptions(srcLang: String?, toLang: String?, gemKey: String?): Boolean {
            return try {
                if (srcLang != null && srcLang.isNotBlank()) ytCaptureLang = srcLang.trim()
                if (toLang != null) ytCaptureToLang = toLang.trim()
                if (gemKey != null) ytCaptureGemKey = gemKey.trim()
                YoutubeAudioCaptureService.setOptions(ytCaptureLang, ytCaptureToLang, ytCaptureGemKey)
                true
            } catch (t: Throwable) {
                Log.w(TAG, "setYtAudioOptions 실패: ${t.message}")
                false
            }
        }

        @JavascriptInterface
        fun stopYtAudioCapture(): Boolean {
            return try {
                YoutubeAudioCaptureService.stop(this@MainActivity)
                true
            } catch (t: Throwable) {
                Log.w(TAG, "stopYtAudioCapture 실패: ${t.message}")
                false
            }
        }

        @JavascriptInterface
        fun isYtAudioCapturing(): Boolean = YoutubeAudioCaptureService.running

        @JavascriptInterface
        fun setYtAudioPlaying(on: Boolean): Boolean {
            YoutubeAudioCaptureService.playerPlaying = on
            return true
        }

        @JavascriptInterface
        fun speakStereo(text: String, langTag: String, leftVol: Double, rightVol: Double): String {
            val id = "st" + uttSeq.incrementAndGet()
            val stopAt = speakStopSeq.get()
            ttsBusy = true
            try { deepgramSpeech?.setTtsSuppress(true) } catch (e: Exception) { }   // v332
            ttsEchoText = ttsEchoNorm(text)
            ttsEchoAt = 0L
            val lv = leftVol.toFloat().coerceIn(0f, 1f)
            val rv = rightVol.toFloat().coerceIn(0f, 1f)
            ui.post {
                if (speakStopSeq.get() != stopAt) { endTtsSession(); try { emit("ttsDone", "id" to id) } catch (t: Throwable) { }; return@post }
                if (earphoneMode) {
                    // v232 🎧 이어폰 모드 — SCO 를 쓰지 않으므로 A2DP 대기 없이 바로 고음질 스테레오로 출력
                    doSpeakStereo(text, langTag, id, lv, rv, stopAt)
                } else {
                    doSpeakStereo(text, langTag, id, lv, rv, stopAt)
                }
            }
            return id
        }

        /**
         * v230 🔔 이어폰 턴 알림음 — 화면을 보지 않아도 지금이 누구 차례인지 귀로 구분한다.
         *   · kind == "other" (상대 언어 tl 턴) → 밝고 경퀘한 2음 "딩동!" (660Hz → 880Hz)
         *   · 그 밖(내 언어 sl 턴)        → 낮고 부드러운 1음 "딩~" (440Hz)
         */
        @JavascriptInterface
        fun playTurnCue(kind: String): Boolean {
            val other = (kind == "other" || kind == "tl")
            ui.post { playEarCue(other, "both") }
            return true
        }

        /** v318 🎧 차례 쪽 귀에만 띵 — side: "L" | "R" | "both" (인터리브 스테레오 PCM · CHANNEL_OUT_STEREO) */
        @JavascriptInterface
        fun playTurnCueSide(kind: String, side: String): Boolean {
            val other = (kind == "other" || kind == "tl")
            val sd = when (side) {
                "L", "l", "left" -> "L"
                "R", "r", "right" -> "R"
                else -> "both"
            }
            ui.post { playEarCue(other, sd) }
            return true
        }

        /** v318 🎧 현재 오디오 출력 경로 — {"route":"A2DP|WIRED|BLE|SCO|SPEAKER","a2dp":true,"wired":false,"ble":false,"sco":false,"bt":true} */
        @JavascriptInterface
        fun getAudioRoute(): String {
            return try {
                val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
                val outs = am?.getDevices(AudioManager.GET_DEVICES_OUTPUTS) ?: emptyArray()
                val a2dp = outs.any { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP }
                val wired = outs.any { it.type == AudioDeviceInfo.TYPE_WIRED_HEADSET || it.type == AudioDeviceInfo.TYPE_WIRED_HEADPHONES || it.type == AudioDeviceInfo.TYPE_USB_HEADSET }
                val ble = Build.VERSION.SDK_INT >= 31 && outs.any { it.type == AudioDeviceInfo.TYPE_BLE_HEADSET || it.type == AudioDeviceInfo.TYPE_BLE_SPEAKER }
                val sco = am != null && isBluetoothCommOpen(am)
                org.json.JSONObject().put("route", routeClassNow()).put("a2dp", a2dp).put("wired", wired).put("ble", ble).put("sco", sco).put("bt", bluetoothEnabled()).toString()
            } catch (t: Throwable) {
                "{\"route\":\"SPEAKER\",\"a2dp\":false,\"wired\":false,\"ble\":false,\"sco\":false,\"bt\":false}"
            }
        }

        /** v322 🔬 BT/오디오 진단 JSON (읽기 전용) — route · a2dp/sco/wired/ble · commDev · mode · scoOn · cue · stereo · pauseMs */
        @JavascriptInterface
        fun getAudioDiag(): String {
            return try {
                val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
                val outs = try { am?.getDevices(AudioManager.GET_DEVICES_OUTPUTS) ?: emptyArray() } catch (t: Throwable) { emptyArray() }
                val o = org.json.JSONObject()
                o.put("v", 323)
                o.put("route", routeClassNow())
                o.put("a2dp", outs.any { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_A2DP })
                o.put("wired", outs.any { it.type == AudioDeviceInfo.TYPE_WIRED_HEADSET || it.type == AudioDeviceInfo.TYPE_WIRED_HEADPHONES || it.type == AudioDeviceInfo.TYPE_USB_HEADSET })
                o.put("ble", Build.VERSION.SDK_INT >= 31 && outs.any { it.type == AudioDeviceInfo.TYPE_BLE_HEADSET || it.type == AudioDeviceInfo.TYPE_BLE_SPEAKER })
                o.put("sco", am != null && isBluetoothCommOpen(am))
                o.put("bt", bluetoothEnabled())
                val cd = try { am?.communicationDevice } catch (t: Throwable) { null }
                o.put("commDev", cd?.type ?: -1)
                o.put("mode", am?.mode ?: -1)
                val scoOn = try { am?.isBluetoothScoOn ?: false } catch (t: Throwable) { false }
                o.put("scoOn", scoOn)
                o.put("noSco", autoStereoNoSco)
                /* v327 ⏱️ 지금 TTS→마이크 갭(ms) — autoStereoNoSco 600 · 핸즈프리 250 · 스피커 1500 (진단 칩 gap=) */
                o.put("ttsGap", if (earphoneMode) EARPHONE_TTS_MIC_GAP_MS else if (autoStereoNoSco) AUTO_EAR_TTS_MIC_GAP_MS else TTS_MIC_GAP_MS)
                /* v326 🔎 오디오 모드·SCO 변경 추적 — am=모드×3으로바꾼횟수(last=마지막 호출 chg=관찰된 변화수) */
                try { amObserve(am, "diag") } catch (t: Throwable) { }
                o.put("amN", amCallN)
                o.put("amN3", amCallN3)
                o.put("amSco", amCallSco)
                o.put("amLast", amCallLast)
                o.put("amChg", amChgN)
                o.put("amChgLast", amChgLast)
                o.put("earM", earphoneMode)
                o.put("btMic", earphoneBtMicTest)
                /* v330 🔎 이어폰 버튼(MediaSession) 수신·전달 진단 · 포커스 종류 · noSco 가드가 정리한 횟수/호출원 */
                o.put("earKeyEv", earKeyEvN)
                o.put("earKeyEvCode", earKeyEvCode)
                o.put("earKeyN", earKeyN)
                o.put("earKeyCode", earKeyCode)
                o.put("earKeyRet", earKeyRet)
                o.put("focusKind", focusKind)
                o.put("amGuardN", amScoGuardN)
                o.put("amGuardRetry", amScoGuardRetry)
                o.put("amScoSrc", amScoSrc)
                o.put("cue", diagCue ?: org.json.JSONObject())
                o.put("cueCount", diagCueCount)
                o.put("stereo", diagStereo ?: org.json.JSONObject())
                o.put("pauseMs", diagPauseDelayMs)
                o.toString()
            } catch (t: Throwable) {
                "{}"
            }
        }

        /** v318 🎧 자동모드 이어폰 원터치용 Activity MediaSession 켜기/끄기 (JS 가 자동모드일 때만 true) */
        @JavascriptInterface
        fun setAutoMediaSession(on: Boolean): Boolean {
            ui.post { if (on) startAutoMediaSession() else stopAutoMediaSession() }
            return true
        }

        /** v323 🎧 자동 모드(A2DP 스테레오) SCO 완전 차단 — JS dialogLabel 이 dialogOn + 이어폰 연결일 때 true, 끄면 false 로 알려 준다
         *   · 켜질 때: earScoKeep() 조건 없이 무조건 남아 있는 통화(SCO) 장치·MODE_IN_COMMUNICATION 을 정리한다 (mode=0 · commDev≠7 · scoOn=0)
         *   · autoStereoNoSco 가 켜져 있는 동안 earScoKeep() 은 false — 잔존 earphoneMode·earphoneBtMicTest 플래그를 무시한다
         *   · 켜져 있는 동안 canUseBluetoothMic() · acquireBluetoothMic() · beginListen 은 SCO/HFP 로 절대 들어가지 않는다
         *   · 핸즈프리 주머니 모드는 자동 모드를 끈 뒤(dialogOn=false → setAutoStereoMode(false)) 정상 동작한다 */
        @JavascriptInterface
        fun setAutoStereoMode(on: Boolean): Boolean {
            return try {
                autoStereoNoSco = on
                /* v323: on 이면 earScoKeep() 조건 없이 무조건 정리 — 잔존 earphoneMode·earphoneBtMicTest 플래그가 있어도
                   mode=0 · commDev≠7 · scoOn=0 으로 강제 정리한다 (주머니 모드 재시작 시 JS 가 setAutoStereoMode(false) 먼저) */
                if (on) {
                    btColdStart = false
                    WhisperSpeech.bluetoothMic = false
                    try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }
                    try { deepgramSpeech?.setNoScoMode(true) } catch (t: Throwable) { }
                    try { releaseBluetoothMic(force = true) } catch (t: Throwable) { }
                    try { clearCommAudioForStereo() } catch (t: Throwable) { }
                    Log.i(TAG, "v323 자동모드 스테레오 SCO 차단 ON → 통화 라우팅 정리 (noSco=true)")
                    /* v326 🛡️ 켜져 있는 동안 1초마다 통화 라우팅이 다시 켜졌는지 보고 바로 정리 */
                    ui.post {
                        try { autoScoGuardTick("on") } catch (t: Throwable) { }
                        try { ui.removeCallbacks(autoScoGuardRunnable); ui.postDelayed(autoScoGuardRunnable, AUTO_SCO_GUARD_MS) } catch (t: Throwable) { }
                    }
                } else {
                    try { deepgramSpeech?.setNoScoMode(false) } catch (t: Throwable) { }
                    ui.post { try { ui.removeCallbacks(autoScoGuardRunnable) } catch (t: Throwable) { } }
                }
                true
            } catch (t: Throwable) {
                Log.w(TAG, "v323 setAutoStereoMode 실패: ${t.message}")
                false
            }
        }

        /** v325 🎵 대기 진입 — 멜로디 루프(양쪽 귀 9%) 시작 → (v332: 텀 0ms) 바로 차례 언어 대기 안내(멜로디 3.5%로 낮춤) → 끝나면 다시 9%
         *  · withEar=true 면 "이어폰을 한 번 터치하면…", false 면 "재개 버튼을 누르면…" 안내 (미리 합성한 WAV · 앞 200ms 무음 패딩으로 BT시작 잘림 방지) */
        @JavascriptInterface
        fun pauseBegin(langCode: String, withEar: Boolean): Boolean {
            return try {
                /* v337 ⚡ 대기 진입 — Deepgram warm 선연결을 즉시 닫는다 (과금 방어) */
                try { deepgramSpeech?.setKeepAlive(false) } catch (t: Throwable) { }
                val lc = v325Lang(langCode)
                val res = if (withEar) v325GuideEarRes(lc) else v325GuideNoRes(lc)
                /* v326: 안내 소리도 MediaPlayer — 준비 실패면 false → JS 가 commonGuide(TTS) 로 폴백 */
                if (ensureClipPlayer(res) == null) {
                    Log.w(TAG, "v326 pauseBegin 안내 플레이어 준비 실패 lc=$lc ear=$withEar → TTS 폴백")
                    return false
                }
                val seq = ++pauseSeq
                ui.post {
                    try {
                        if (seq != pauseSeq) return@post
                        stopVoiceClipNow()
                        val t0 = SystemClock.uptimeMillis()
                        try { autoScoGuardTick("pauseBegin") } catch (t: Throwable) { }   // v326 🛡️ 멜로디 시작 전 통화 라우팅 정리(있으면)
                        startPauseMusicNow()
                        ui.postDelayed({
                            try {
                                if (seq != pauseSeq) return@postDelayed
                                val lead = SystemClock.uptimeMillis() - t0
                                try { autoScoGuardTick("pauseGuide") } catch (t: Throwable) { }   // v326 🛡️ 안내 전에도 확인
                                duckPauseMusic(true)
                                val dur = playVoiceClipNow(res, PAUSE_CLIP_GAIN) { if (seq == pauseSeq) duckPauseMusic(false) }
                                /* v326: 완료 콜백이 오지 않는 경우 대비 — 안내 길이 뒤에는 멜로디 음량을 반드시 9% 로 되돌린다 */
                                if (dur > 0L) ui.postDelayed({ if (seq == pauseSeq) duckPauseMusic(false) }, dur + 500L)
                                if (dur <= 0L) duckPauseMusic(false)
                                diagPauseGuideLang = lc
                                diagPauseGuideLeadMs = lead
                                diagPauseGuideDurMs = dur
                                emit("pauseGuideDiag", "lang" to lc, "ear" to withEar, "leadMs" to lead, "durMs" to dur, "played" to dur, "engine" to "mp")
                            } catch (t: Throwable) { Log.w(TAG, "v326 pauseGuide 실패: ${t.message}") }
                        }, PAUSE_GUIDE_LEAD_MS)
                    } catch (t: Throwable) { Log.w(TAG, "v326 pauseBegin 실패: ${t.message}") }
                }
                true
            } catch (t: Throwable) {
                Log.w(TAG, "v326 pauseBegin 오류: ${t.message}")
                false
            }
        }

        /** v423 130: 오너 모드 대기 진입 — 음성 안내(목소리) 없이 기존 잔잔한 대기 멜로디만 재생한다 (이어폰 미연결 스피커에서도 들림 · USAGE_MEDIA)
         *  · pauseBegin 과 달리 안내 클립을 재생하지 않는다 · 멜로디는 pauseEnd 로 멈춘다 */
        @JavascriptInterface
        fun pauseMelodyOnly(): Boolean {
            return try {
                try { deepgramSpeech?.setKeepAlive(false) } catch (t: Throwable) { }
                if (ensurePauseMusic() == null) return false
                val seq = ++pauseSeq
                ui.post {
                    try {
                        if (seq != pauseSeq) return@post
                        stopVoiceClipNow()
                        try { autoScoGuardTick("pauseMelody") } catch (t: Throwable) { }
                        startPauseMusicNow()
                    } catch (t: Throwable) { Log.w(TAG, "v423 pauseMelodyOnly 실패: ${t.message}") }
                }
                true
            } catch (t: Throwable) {
                Log.w(TAG, "v423 pauseMelodyOnly 오류: ${t.message}")
                false
            }
        }

        /** v423 ① → v431 169 → v433: 상단 상태바 + 하단 내비게이션 바 둘 다 몰입형 숨김/표시 (JS: AndroidBridge.setNavBarHidden(true|false))
         *  · true  → applyImmersiveNavBar423() — onCreate·onStart·onResume·포커스 때마다 반복 요청되는 것과 같은 경로
         *  · false → 잠깐 보여 주되 자동 재숨김은 멈춘다(immersiveNavOn=false) */
        @JavascriptInterface
        fun setNavBarHidden(hidden: Boolean): Boolean {
            ui.post {
                try {
                    val w = window ?: return@post
                    if (hidden) {
                        applyImmersiveNavBar423()
                        try { rootFrame.requestApplyInsets() } catch (t0: Throwable) { }
                        return@post
                    }
                    immersiveNavOn = false
                    val c = WindowCompat.getInsetsController(w, w.decorView)
                    c.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                    /* v431 169: 상태바(시계·배터리)까지 함께 숨기고, 스와이프할 때만 잠깐 보여 준다 */
                    val bars = WindowInsetsCompat.Type.navigationBars() or WindowInsetsCompat.Type.statusBars()
                    try { c.show(bars) } catch (tS: Throwable) { }
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                        try { w.insetsController?.show(WindowInsets.Type.statusBars() or WindowInsets.Type.navigationBars()) } catch (tN: Throwable) { }
                    } else {
                        try {
                            @Suppress("DEPRECATION")
                            w.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                        } catch (tL: Throwable) { }
                    }
                    try { if (powerSaveOverlayOn) paintSystemBars423(Color.BLACK) else paintSystemBars423(Color.parseColor(themeColorHex)) } catch (tC: Throwable) { }
                    try { rootFrame.requestApplyInsets() } catch (t0: Throwable) { }
                } catch (t: Throwable) { Log.w(TAG, "v423 navBar 토글 실패: ${t.message}") }
            }
            return true
        }

        /** v434 169: 절전/대기 화면(#v431Oled) 진입/해제 (JS: AndroidBridge.setPowerSaveOverlay(true|false))
         *  · 켜면 상태바·내비게이션 바를 검정(Color.BLACK)으로 칠하고 systemBars 를 즉시 숨긴다(statusBarColor/navigationBarColor=BLACK + hide)
         *  · 끄면 가게 테마 색으로 되돌리고 다시 숨긴다 */
        @JavascriptInterface
        fun setPowerSaveOverlay(on: Boolean): Boolean {
            ui.post {
                try {
                    powerSaveOverlayOn = !!on
                    val w = window ?: return@post
                    try { paintSystemBars423(if (powerSaveOverlayOn) Color.BLACK else Color.parseColor(themeColorHex)) } catch (t0: Throwable) { }
                    if (powerSaveOverlayOn || immersiveNavOn) applyImmersiveNavBar423()
                    try { rootFrame.requestApplyInsets() } catch (t2: Throwable) { }
                    Log.i(TAG, "v434 절전 화면 시스템 바 " + (if (powerSaveOverlayOn) "검정+숨김" else "테마색 복귀"))
                } catch (t: Throwable) { Log.w(TAG, "v434 절전 화면 시스템 바 적용 실패: ${t.message}") }
            }
            return true
        }

        /** v423 ①: 상태바·내비게이션 바 색을 가게(지점) 테마 색과 동기화 (JS: AndroidBridge.setThemeColor('#2563EB'))
         *  v424: 삼성 One UI·Android 15+ edge-to-edge 대응 — scrim 제거 · decorView/rootFrame 배경 · 구형 플래그까지 한 번에 */
        @JavascriptInterface
        fun setThemeColor(hex: String): Boolean {
            return try {
                val c = Color.parseColor(hex.trim())
                ui.post {
                    try {
                        themeColorHex = hex.trim()
                        /* v434 169: 절전 화면 중에는 테마색이 바뀌어도 검정 유지 */
                        if (powerSaveOverlayOn) paintSystemBars423(Color.BLACK) else paintSystemBars423(c)
                    } catch (t: Throwable) { Log.w(TAG, "v423 themeColor 적용 실패: ${t.message}") }
                }
                true
            } catch (t: Throwable) { false }
        }

        /** v423 ①: 마지막으로 적용한 시스템 바 색 (진단용) */
        @JavascriptInterface
        fun getThemeColor(): String = themeColorHex

        /** v325 🎵 대기 종료(재개·정지) — 멜로디를 즉시 멈춘다 (v326: MediaPlayer pause + seekTo(0))
         *  · v328: 여기서 stopVoiceClipNow() 를 부르지 않는다 — 재개 순간 pauseEnd 의 ui.post{stopVoiceClipNow} 가
         *    바로 뒤 playSpeakCue 의 playVoiceClipNow 보다 늦게 실행되면 Speak 큐(「차례」)가 첫 음절에서 잘렸다.
         *    안내·큐 클립 정지는 stopAudioAll 쪽 JS 의 stopVoiceClip() 이 맡고, 재개 때는 playVoiceClipNow 가
         *    재생 직전에 stopVoiceClipLocked() 로 앞 클립을 한 번에 바꿔 단다. */
        @JavascriptInterface
        fun pauseEnd(): Boolean {
            pauseSeq++
            ui.post {
                try { stopPauseMusicNow() } catch (t: Throwable) { }
                try { stopPauseGuideClipNow() } catch (t: Throwable) { }   /* v336 대기 안내 멘트만 정지 — 새 Speak 큐(차례)는 유지 */
            }
            return true
        }

        /** v325 🎤 차례 안내(Speak 큐) — 차례 언어로 짧은 멘트를 양쪽 귀에 즉시 재생. 돌려주는 값 = 길이 ms (0 = 실패/없음)
         *  · v326: MediaPlayer 로 재생 · 플레이어 준비 실패면 0 → JS 가 TTS(speakText) 폴백 */
        /** v338 🔇 차례 안내(Speak 큐) — 이어폰(출력)이 연결됐을 때만 재생한다.
         *  · 폰 스피커로 「차례」/「Turn」이 나가면 폰 마이크가 되들어 무한 핑퐁(차례↔턴)이 된다 → 미연결이면 0을 돌려주고 재생하지 않는다
         *  · JS(v318 speakCue)도 earbudConnected() 로 먼저 막는다 (이중 방어) */
        @JavascriptInterface
        fun playSpeakCue(langCode: String): Int {
            if (!isEarbudConnectedNow()) return 0
            val t0 = SystemClock.uptimeMillis()
            return try {
                val lc = if (v325Lang(langCode) == "ko") "ko" else "en"   /* v325 최종: ko 「차례」 · 그 밖 「Turn」 */
                val res = v325CueRes(lc)
                val wav = clipFor(res) ?: return 0
                val dur = framesDurMs(wav)
                if (ensureClipPlayer(res) == null) {
                    Log.w(TAG, "v326 playSpeakCue 플레이어 준비 실패 lc=$lc → TTS 폴백")
                    return 0
                }
                ui.post {
                    try {
                        if (SystemClock.uptimeMillis() - t0 > 1500L) return@post   // 늦게 도착한 큐는 버린다
                        try { autoScoGuardTick("speakCue") } catch (t: Throwable) { }   // v326 🛡️ 큐 재생 전 통화 라우팅 정리(있으면)
                        val played = playVoiceClipNow(res, SPEAK_CUE_GAIN, null)
                        val lat = SystemClock.uptimeMillis() - t0
                        diagSpeakCueLang = lc
                        diagSpeakCueDurMs = dur
                        diagSpeakCueLatMs = lat
                        emit("speakCueDiag", "lang" to lc, "durMs" to dur, "latMs" to lat, "played" to played, "engine" to "mp")
                    } catch (t: Throwable) { Log.w(TAG, "v326 playSpeakCue 재생 실패: ${t.message}") }
                }
                dur.toInt()
            } catch (t: Throwable) {
                Log.w(TAG, "v326 playSpeakCue 실패: ${t.message}")
                0
            }
        }

        /** v325 🎤 재생 중인 안내·Speak 큐를 즉시 멈춘다 */
        @JavascriptInterface
        fun stopVoiceClip(): Boolean {
            ui.post { try { stopVoiceClipNow() } catch (t: Throwable) { } }
            return true
        }

        /** v325 🎵 안내·Speak 큐 소리와 멜로디를 미리 읽어 둔다 (자동 모드 시작 때 한 번)
         *  · v326: 지연에 민감한 Speak 큐(차례/Turn)는 리소스별 MediaPlayer 를 미리 만들어 준비해 둔다 — 나머지 안내 클립은 처음 쓸 때 생성 */
        @JavascriptInterface
        fun preloadVoiceClips(): Boolean {
            if (clipsPreloaded) return true
            clipsPreloaded = true
            Thread({
                try {
                    for (lc in V325_LANGS) {
                        clipFor(v325CueRes(lc))
                        clipFor(v325GuideEarRes(lc))
                        clipFor(v325GuideNoRes(lc))
                    }
                    Log.i(TAG, "v326 안내·Speak 큐 클립 미리 읽기 완료 (${V325_LANGS.size}개 언어)")
                } catch (t: Throwable) { Log.w(TAG, "v326 preload 실패: ${t.message}") }
            }, "jb326-preload").start()
            ui.post {
                try {
                    val t0 = SystemClock.uptimeMillis()
                    ensureClipPlayer(R.raw.jb_sc_ko)
                    ensureClipPlayer(R.raw.jb_sc_en)
                    Log.i(TAG, "v326 Speak 큐 MediaPlayer 미리 준비 (${SystemClock.uptimeMillis() - t0}ms)")
                    ensurePauseMusic()
                } catch (t: Throwable) { Log.w(TAG, "v326 MediaPlayer preload 실패: ${t.message}") }
            }
            return true
        }

        @JavascriptInterface
        fun startSosSiren(): Boolean {
            ui.post { sirenStart() }
            return true
        }

        @JavascriptInterface
        fun stopSosSiren(): Boolean {
            ui.post { sirenStop() }
            return true
        }

        @JavascriptInterface
        fun isSosSirenOn(): Boolean = sirenOn

        @JavascriptInterface
        fun startListening(langTag: String, continuous: Boolean, interim: Boolean) {
            // v177: 듣기 요청마다 번호를 매긴다 — 읽기 때문에 미뤄 둔 시작이 뒤늦게 살아나지 않게
            listenReqSeq++
            val seq = listenReqSeq
            // v230 🎧 이어폰 모드 — NativeSpeechRecognition 브리지: 대기속도(silenceMs)가 최소 1,450ms 이상으로 넘어가게 보장
            //   (WhisperSpeech.silenceEndMs 를 포함해 모든 인식 경로가 문장 중간 쉼에서 끊기지 않게)
            if (earphoneMode) {
                val minMs = maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong())
                    .coerceAtMost(EARPHONE_MAX_SILENCE_MS)
                WhisperSpeech.silenceEndMs = minMs.toInt()
            }
            ui.post {
                if (seq != listenReqSeq) return@post
                /* v237 📞 통화 중에는 이어폰 모드 듣기를 열지 않는다 (통화가 끝나면 자동 재개) */
                if (earphoneMode && earphonePausedByCall) {
                    emit("srError", "code" to "no-speech")
                    emit("srEnd")
                    return@post
                }
                beginListen(langTag, continuing = continuous, wantInterim = interim)
            }
        }

        @JavascriptInterface
        fun stopListening() {
            // v177: 아직 걸리지 않은(읽기 뒤로 미뤄 둔) 듣기 요청은 여기서 버린다
            listenReqSeq++
            ui.post {
                // v201: Deepgram 직접 마이크 — 지금까지 들은 것만으로 인식하고 올린다
                // v204: 실시간 스트리밍 — stop() 이 Finalize 로 남은 오디오의 최종 결과를 바로 받아 온다
                val ds = deepgramSpeech
                if (ds != null && ds.isRunning) {
                    ds.stop()
                    return@post
                }
                val ws = speech
                if (ws != null && ws.isRunning) {
                    ws.stop()          // 지금까지 들은 것만으로 whisper 인식
                    return@post
                }
                try {
                    recognizer?.stopListening()
                } catch (e: Exception) {
                    // 무시
                }
            }
        }

        @JavascriptInterface
        fun cancelListening() {
            listenReqSeq++
            ui.post {
                srGeneration++
                try {
                    deepgramSpeech?.cancel()       // v201: Deepgram 듣던 것도 버린다
                } catch (e: Exception) {
                    // 무시
                }
                try {
                    speech?.cancel()
                } catch (e: Exception) {
                    // 무시
                }
                destroyRecognizer()
                // v135: 듣기를 그만두면 이어폰 통화 라우팅도 풀어 음악이 다시 나오게 한다
                releaseBluetoothMic()
            }
        }

        /**
         * v150: 화면이 "대기시간이 지났다 — 지금 받아 적은 글로 바로 번역한다" 고 판단했을 때 부른다.
         *  구글 인식기는 onPartialResults 로 글자를 다 적어 주고도 onResults 는 1.5~2.5초 늦게 준다.
         *  화면이 그 마무리를 기다리지 않고 번역을 시작하므로, 인식기는 여기서 그 자리에서 닫는다.
         *  generation 을 올리고 인식기를 파기하기 때문에 늦게 도착하는 onResults/onPartialResults 는
         *  모두 버려진다 (같은 문장이 두 번 번역되지 않는다).
         */
        @JavascriptInterface
        fun finishPartialNow() {
            ui.post {
                srGeneration++
                try {
                    deepgramSpeech?.cancel()       // v201: Deepgram 듣던 것도 버린다
                } catch (e: Exception) {
                    // 무시
                }
                try {
                    speech?.cancel()
                } catch (e: Exception) {
                    // 무시
                }
                destroyRecognizer()
                releaseBluetoothMic()
            }
        }

        /**
         * v158: 🚕 택시 — 그 나라에서 많이 쓰는 택시 앱이 이 폰에 깔려 있는지 확인한다.
         *  Android 11+ 는 패키지 가시성 때문에 보이지 않는 앱의 실행 인텐트를 null 로 준다.
         *  그래서 AndroidManifest 의 <queries> 에 택시 앱 패키지들을 적어 두었다.
         *  화면은 이 값으로 앱 카드에 "✅ 설치됨" 을 붙인다.
         */
        @JavascriptInterface
        fun isAppInstalled(pkg: String?): Boolean {
            val p = (pkg ?: "").trim()
            if (p.isEmpty()) return false
            return try {
                packageManager.getLaunchIntentForPackage(p) != null
            } catch (t: Throwable) {
                Log.w(TAG, "isAppInstalled 실패: $p ${t.message}")
                false
            }
        }

        /**
         * v158: 🚕 택시 — 깔린 앱을 열고, 없으면 Play 스토어(또는 웹 스토어)로 보낸다.
         *  ① deepLink(예: uber://) 가 있으면 먼저  ② 앱 실행 인텐트  ③ market://  ④ https 스토어 순서.
         *  돌려주는 값 = "app"(앱을 열었다) · "store"(스토어·웹을 열었다) · "fail"
         */
        @JavascriptInterface
        fun launchAppOrStore(pkg: String?, deepLink: String?): String {
            val p = (pkg ?: "").trim()
            val deep = (deepLink ?: "").trim()
            if (p.isEmpty()) return "fail"
            if (deep.isNotEmpty()) {
                try {
                    val i = Intent(Intent.ACTION_VIEW, Uri.parse(deep))
                    i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    startActivity(i)
                    return "app"
                } catch (t: Throwable) {
                    Log.w(TAG, "deepLink 열기 실패: $deep ${t.message}")
                }
            }
            try {
                val li = packageManager.getLaunchIntentForPackage(p)
                if (li != null) {
                    li.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    startActivity(li)
                    return "app"
                }
            } catch (t: Throwable) {
                Log.w(TAG, "앱 열기 실패: $p ${t.message}")
            }
            try {
                val m = Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=$p"))
                m.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(m)
                return "store"
            } catch (t: Throwable) {
                Log.w(TAG, "market 열기 실패: $p ${t.message}")
            }
            return try {
                val w = Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=$p"))
                w.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                startActivity(w)
                "store"
            } catch (t: Throwable) {
                Log.w(TAG, "스토어 웹 열기 실패: $p ${t.message}")
                "fail"
            }
        }

        /**
         * v158: 🖼️ 메뉴판·영수증 PNG 를 폰 사진첩 Pictures/JuneBee 에 저장한다.
         *  · Android 10(Q, API 29) 이상 — MediaStore + RELATIVE_PATH, IS_PENDING 로 반쯤 쓰인 사진이 안 보이게
         *  · Android 7~9(API 24~28) — Pictures/JuneBee 폴더에 직접 쓰고 MediaScanner 로 사진첩에 알린다
         *  dataUrl 은 "data:image/png;base64,..." 앞머리가 있어도 없어도 된다.
         *  돌려주는 값 = "ok:<uri 또는 경로>" · "err:<이유>"
         */
        @JavascriptInterface
        fun savePngToGallery(dataUrl: String?, filename: String?): String {
            val raw = (dataUrl ?: "").trim()
            if (raw.isEmpty()) return "err:empty"
            val comma = raw.indexOf(',')
            val b64 = if (raw.startsWith("data:") && comma > 0) raw.substring(comma + 1) else raw
            if (b64.isEmpty()) return "err:empty"
            var name = (filename ?: "").trim()
            if (name.isEmpty()) name = "june-bee"
            name = name.replace(Regex("[^A-Za-z0-9._-]"), "_")
            if (name.length > 60) name = name.substring(0, 60)
            if (!name.lowercase(Locale.ROOT).endsWith(".png")) name = "$name.png"
            val bytes = try {
                Base64.decode(b64, Base64.DEFAULT)
            } catch (t: Throwable) {
                return "err:base64"
            }
            if (bytes.isEmpty()) return "err:base64"
            val bmp = try {
                BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
            } catch (t: Throwable) {
                null
            } ?: return "err:decode"
            return try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    val values = ContentValues()
                    values.put(MediaStore.Images.Media.DISPLAY_NAME, name)
                    values.put(MediaStore.Images.Media.MIME_TYPE, "image/png")
                    values.put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/JuneBee")
                    values.put(MediaStore.Images.Media.IS_PENDING, 1)
                    val resolver = contentResolver
                    val uri = resolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                        ?: return "err:insert"
                    var wrote = false
                    try {
                        resolver.openOutputStream(uri)?.use { out ->
                            wrote = bmp.compress(Bitmap.CompressFormat.PNG, 100, out)
                        }
                    } catch (t: Throwable) {
                        Log.w(TAG, "사진첩 쓰기 실패: ${t.message}")
                    }
                    if (!wrote) {
                        try {
                            resolver.delete(uri, null, null)
                        } catch (t: Throwable) {
                            // 무시
                        }
                        return "err:write"
                    }
                    val done = ContentValues()
                    done.put(MediaStore.Images.Media.IS_PENDING, 0)
                    try {
                        resolver.update(uri, done, null, null)
                    } catch (t: Throwable) {
                        // 무시
                    }
                    "ok:$uri"
                } else {
                    val dir = File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES), "JuneBee")
                    if (!dir.exists() && !dir.mkdirs()) return "err:mkdir"
                    var f = File(dir, name)
                    var n = 1
                    while (f.exists()) {
                        f = File(dir, name.removeSuffix(".png") + "_" + n + ".png")
                        n++
                    }
                    FileOutputStream(f).use { out ->
                        if (!bmp.compress(Bitmap.CompressFormat.PNG, 100, out)) return "err:write"
                    }
                    try {
                        MediaScannerConnection.scanFile(
                            this@MainActivity, arrayOf(f.absolutePath), arrayOf("image/png"), null
                        )
                    } catch (t: Throwable) {
                        Log.w(TAG, "MediaScanner 실패: ${t.message}")
                    }
                    "ok:${f.absolutePath}"
                }
            } catch (t: Throwable) {
                Log.w(TAG, "사진첩 저장 실패: ${t.message}")
                "err:" + (t.message ?: "fail")
            }
        }

        /* ------------------------------------------------------------------
           v159: 🎙️ 오프라인 음성 녹음기
             준 요청(2026-12-16): "요즘 종이 펜을 안 들고 다니니까 낙서장이랑 녹음기 넣자"
             · 앱 전용 폴더 filesDir/voice_recs/rec_YYYYMMDD_HHmmss.m4a (AAC) — 인터넷·유심·외부 저장소 없이
               비행기 모드에서도 녹음되고 그대로 남는다
             · 녹음을 시작하기 전에 읽어 주기(TTS)·음성인식기를 멈춘다 (마이크를 두고 다투지 않게)
             · JsBridge 는 웹뷰의 자바스크립트 스레드에서 불리므로, MediaRecorder·MediaPlayer 는
               onUiBlocking 으로 화면 스레드에 넘기고 결과만 돌려준다
           ------------------------------------------------------------------ */

        /** 🎙️ 녹음 시작 — {"ok":true,"name":"rec_….m4a","path":"…"} · {"ok":false,"err":"perm"|"busy"|…} */
        @JavascriptInterface
        fun startVoiceRec(): String = onUiBlocking(7000) { startRecNow() }

        /** 🎙️ 녹음 멈춤 — 저장된 파일명·길이(ms)·크기를 돌려준다 */
        @JavascriptInterface
        fun stopVoiceRec(): String = onUiBlocking(7000) { stopRecNow() }

        /** 🎙️ 저장된 녹음 목록 — [{name,size,durationMs,mtime}] (최근이 앞) */
        @JavascriptInterface
        fun listVoiceRecs(): String = onUiBlocking(9000) { listRecsNow() }

        /** 🎙️ 녹음 듣기 — {"ok":true,"name":"rec_….m4a"} · {"ok":false,"err":"…"} */
        @JavascriptInterface
        fun playVoiceRec(name: String?): String = onUiBlocking(7000) { playRecNow(name) }

        /** 🎙️ 듣기 중지 */
        @JavascriptInterface
        fun stopPlayVoiceRec(): String = onUiBlocking(5000) {
            stopRecPlayer()
            try {
                JSONObject().put("ok", true).toString()
            } catch (t: Throwable) {
                "{\"ok\":true}"
            }
        }

        /** 🎙️ 녹음 파일 하나 지우기 (파일 이름은 voice_recs 안의 rec_*.m4a 만 받는다) */
        @JavascriptInterface
        fun deleteVoiceRec(name: String?): Boolean = onUiBlocking(5000) {
            if (deleteRecNow(name)) "1" else "0"
        } == "1"

        /* ---- v179 🔔 숙소 막차 출발 1시간 전 알림 ----
           · setLastTrainAlarm(atMs, 제목, 본문) → AlarmManager 로 그 시각에 LastTrainAlarmReceiver 를 깨운다
             돌려주는 값: "ok" 예약됨 · "perm" Android 13+ 알림 권한 필요(물어보는 중) · "past" 이미 지난 시각 · "err" 실패
           · cancelLastTrainAlarm() → 예약 취소 + 떠 있는 알림 지움 (토글 끌 때)
           · getLastTrainAlarmAt() → 기기에 남은 예약 시각(ms) · hasNotificationPermission() · requestNotificationPermission() */
        @JavascriptInterface
        fun setLastTrainAlarm(atMs: Long, title: String?, text: String?): String =
            onUiBlocking(5000) { setLtAlarmNow(atMs, title, text) }

        @JavascriptInterface
        fun cancelLastTrainAlarm(): Boolean =
            onUiBlocking(5000) { if (cancelLtAlarmNow()) "1" else "0" } == "1"

        @JavascriptInterface
        fun getLastTrainAlarmAt(): Long = try { ltAlarmPrefs.getLong("alarm_at", 0L) } catch (t: Throwable) { 0L }

        @JavascriptInterface
        fun hasNotificationPermission(): Boolean = Build.VERSION.SDK_INT < 33 ||
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED

        @JavascriptInterface
        fun requestNotificationPermission(): Boolean {
            if (Build.VERSION.SDK_INT >= 33 &&
                checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                ltPermAsked = true
                ui.post { requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), REQ_LT_ALARM) }
                return false
            }
            return true
        }

        /* v333 🆓 0원 무료 번역기 — 본 앱 WebView·Deepgram 음성 코어와 분리된 독립 FreeTransActivity 를 연다 */
        @JavascriptInterface
        fun openFreeTrans(): Boolean {
            ui.post { try { startActivity(Intent(this@MainActivity, FreeTransActivity::class.java)) } catch (t: Throwable) { Log.w(TAG, "openFreeTrans 실패: ${t.message}") } }
            return true
        }
    }

    // =====================================================================
    //  v159 🎙️ 오프라인 녹음기 — 실제 녹음·재생은 여기서 한다 (화면 스레드)
    // =====================================================================

    private fun voiceRecDir(): File {
        val d = File(filesDir, "voice_recs")
        if (!d.exists()) d.mkdirs()
        return d
    }

    private fun newVoiceRecFile(): File {
        val stamp = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(Date())
        var f = File(voiceRecDir(), "rec_$stamp.m4a")
        var n = 1
        while (f.exists()) {
            f = File(voiceRecDir(), "rec_${stamp}_$n.m4a")
            n++
        }
        return f
    }

    /** 파일 이름 확인 — voice_recs 폴더 밖으로 나가는 이름은 받지 않는다 */
    private fun safeRecName(nameIn: String?): String? {
        val n = (nameIn ?: "").trim()
        if (n.isEmpty() || n.length > 80) return null
        if (n.contains('/') || n.contains('\\') || n.contains("..")) return null
        if (!Regex("^[A-Za-z0-9._-]+$").matches(n)) return null
        if (!n.lowercase(Locale.ROOT).endsWith(".m4a")) return null
        return n
    }

    private fun recErr(err: String): String = try {
        JSONObject().put("ok", false).put("err", err).toString()
    } catch (t: Throwable) {
        "{\"ok\":false,\"err\":\"fail\"}"
    }

    /** 자바스크립트 스레드 → 화면 스레드로 넘겨 실행하고 결과 문자열을 기다려 돌려준다 */
    private fun onUiBlocking(timeoutMs: Long, block: () -> String): String {
        if (Looper.myLooper() == Looper.getMainLooper()) return block()
        var out = ""
        val latch = CountDownLatch(1)
        ui.post {
            try {
                out = block()
            } catch (t: Throwable) {
                out = recErr(t.message ?: "ui")
            } finally {
                latch.countDown()
            }
        }
        return try {
            if (latch.await(timeoutMs, TimeUnit.MILLISECONDS)) out else recErr("timeout")
        } catch (e: InterruptedException) {
            recErr("interrupted")
        }
    }

    /* =====================================================================
       v179 🔔 숙소 막차 출발 1시간 전 알림 — AlarmManager + NotificationCompat
         준 요청(2026-12-17): "🔔 출발 1시간 전 알림 토글 … 알람이 울리고 탭하면 앱이 열리도록 … 끄면 예약 알림도 취소"
           · 기기 안 로컬 알림 (서버 없음) · Android 13+ POST_NOTIFICATIONS 권한 확인/요청
           · 시각이 되면 LastTrainAlarmReceiver 가 NotificationCompat 알림을 띄우고, 탭하면 MainActivity 가 열린다
           · 예약 시각은 SharedPreferences(jb_last_train_alarm)에 남겨 getLastTrainAlarmAt() 으로 돌려준다 */
    private val ltAlarmPrefs by lazy { getSharedPreferences("jb_last_train_alarm", MODE_PRIVATE) }
    @Volatile private var ltAlarmPending: Triple<Long, String, String>? = null
    @Volatile private var ltPermAsked = false

    private fun ltAlarmPendingIntent(atMs: Long, title: String, text: String): PendingIntent {
        val i = Intent(this, LastTrainAlarmReceiver::class.java).apply {
            action = ACTION_LT_ALARM
            putExtra(LastTrainAlarmReceiver.EXTRA_AT, atMs)
            putExtra(LastTrainAlarmReceiver.EXTRA_TITLE, title)
            putExtra(LastTrainAlarmReceiver.EXTRA_TEXT, text)
        }
        val flags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M)
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE else PendingIntent.FLAG_UPDATE_CURRENT
        return PendingIntent.getBroadcast(this, LT_ALARM_REQ_CODE, i, flags)
    }

    private fun makeLtAlarmChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try {
                val nm = getSystemService(NotificationManager::class.java)
                if (nm != null && nm.getNotificationChannel(LT_CHANNEL_ID) == null) {
                    val ch = NotificationChannel(LT_CHANNEL_ID, "June bee 막차 1시간 전 알림", NotificationManager.IMPORTANCE_HIGH)
                    ch.description = "숙소 막차 출발 1시간 전 알림"
                    ch.enableVibration(true)
                    nm.createNotificationChannel(ch)
                }
            } catch (t: Throwable) {
                Log.w(TAG, "lt channel: ${t.message}")
            }
        }
    }

    /** 돌려주는 값: "ok" 예약됨 · "perm" Android 13+ 알림 권한 필요 · "past" 이미 지난 시각 · "err" 실패 */
    private fun setLtAlarmNow(atMs: Long, titleIn: String?, textIn: String?): String {
        if (atMs <= System.currentTimeMillis()) return "past"
        val title = titleIn?.takeIf { it.isNotBlank() } ?: LastTrainAlarmReceiver.DEFAULT_TITLE
        val text = textIn?.takeIf { it.isNotBlank() } ?: title
        if (Build.VERSION.SDK_INT >= 33 &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            ltAlarmPending = Triple(atMs, title, text)
            if (!ltPermAsked) {
                ltPermAsked = true
                ui.post { requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), REQ_LT_ALARM) }
            }
            return "perm"
        }
        makeLtAlarmChannel()
        val am = getSystemService(Context.ALARM_SERVICE) as? AlarmManager
        val pi = ltAlarmPendingIntent(atMs, title, text)
        return try {
            if (am != null) {
                if (Build.VERSION.SDK_INT >= 31 && !am.canScheduleExactAlarms()) {
                    am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, atMs, pi)
                } else if (Build.VERSION.SDK_INT >= 23) {
                    am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, atMs, pi)
                } else {
                    am.setExact(AlarmManager.RTC_WAKEUP, atMs, pi)
                }
            }
            ltAlarmPrefs.edit().putLong("alarm_at", atMs).putString("title", title).putString("text", text).apply()
            ltAlarmPending = null
            "ok"
        } catch (t: Throwable) {
            Log.w(TAG, "lastTrainAlarm exact 실패: ${t.message}")
            try {
                am?.set(AlarmManager.RTC_WAKEUP, atMs, pi)
                ltAlarmPrefs.edit().putLong("alarm_at", atMs).apply()
                ltAlarmPending = null
                "ok"
            } catch (t2: Throwable) {
                Log.w(TAG, "lastTrainAlarm 실패: ${t2.message}")
                "err"
            }
        }
    }

    private fun cancelLtAlarmNow(): Boolean {
        try {
            val am = getSystemService(Context.ALARM_SERVICE) as? AlarmManager
            val pi = ltAlarmPendingIntent(0L, "", "")
            am?.cancel(pi)
            pi.cancel()
        } catch (t: Throwable) {
            Log.w(TAG, "lastTrainAlarm cancel: ${t.message}")
        }
        try {
            val nm = getSystemService(Context.NOTIFICATION_SERVICE) as? NotificationManager
            nm?.cancel(LT_NOTIF_ID)
            NotificationManagerCompat.from(this).cancel(LT_NOTIF_ID)
        } catch (t: Throwable) {
        }
        ltAlarmPending = null
        ltAlarmPrefs.edit().remove("alarm_at").apply()
        return true
    }

    @Suppress("DEPRECATION")
    private fun startRecNow(): String {
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            // 권한이 없으면 한 번 묻고, 녹음은 허용된 뒤에 다시 누르면 시작된다
            ui.post { askMicIfNeeded() }
            return recErr("perm")
        }
        if (rec != null) return recErr("busy")
        // 읽어 주기 · 음성인식기를 먼저 멈춘다 (같은 마이크)
        try { speakStopSeq.incrementAndGet() } catch (t: Throwable) { }
        try { tts?.stop() } catch (t: Throwable) { }
        try { srGeneration++ } catch (t: Throwable) { }
        try { speech?.cancel() } catch (t: Throwable) { }
        // v201: Deepgram 직접 마이크도 놓아준다 (같은 마이크를 두 곳에서 잡지 않게)
        try { deepgramSpeech?.cancel() } catch (t: Throwable) { }
        try { destroyRecognizer() } catch (t: Throwable) { }
        try { releaseBluetoothMic() } catch (t: Throwable) { }
        try { stopRecPlayer() } catch (t: Throwable) { }
        val f = newVoiceRecFile()
        var r: MediaRecorder? = null
        return try {
            r = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) MediaRecorder(this) else MediaRecorder()
            r.setAudioSource(MediaRecorder.AudioSource.MIC)
            r.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4)
            r.setAudioEncoder(MediaRecorder.AudioEncoder.AAC)
            r.setAudioChannels(1)
            r.setAudioSamplingRate(44100)
            r.setAudioEncodingBitRate(96000)
            r.setOutputFile(f.absolutePath)
            r.prepare()
            r.start()
            rec = r
            recFile = f
            recStartedAt = System.currentTimeMillis()
            recNameLast = f.name
            JSONObject().put("ok", true).put("name", f.name).put("path", f.absolutePath).toString()
        } catch (t: Throwable) {
            Log.w(TAG, "녹음 시작 실패: ${t.message}")
            try { r?.reset() } catch (e: Throwable) { }
            try { r?.release() } catch (e: Throwable) { }
            rec = null
            recFile = null
            recStartedAt = 0L
            try { if (f.exists()) f.delete() } catch (e: Throwable) { }
            recErr("start:" + (t.message ?: "fail"))
        }
    }

    private fun stopRecNow(): String {
        val r = rec
        val f = recFile
        if (r == null || f == null) return recErr("idle")
        val wall = System.currentTimeMillis() - recStartedAt
        rec = null
        recFile = null
        recStartedAt = 0L
        var stopped = false
        try {
            r.stop()
            stopped = true
        } catch (t: Throwable) {
            Log.w(TAG, "녹음 멈춤 실패: ${t.message}")
        }
        try { r.reset() } catch (t: Throwable) { }
        try { r.release() } catch (t: Throwable) { }
        if (!f.exists() || f.length() <= 0L) {
            try { f.delete() } catch (t: Throwable) { }
            return recErr(if (stopped) "empty" else "stop")
        }
        var dur = recDurationMs(f)
        if (dur <= 0L) dur = wall
        return try {
            JSONObject().put("ok", true)
                .put("name", f.name)
                .put("size", f.length())
                .put("durationMs", dur)
                .put("mtime", f.lastModified())
                .toString()
        } catch (t: Throwable) {
            recErr("json")
        }
    }

    /** 녹음 파일 길이(ms) — MediaMetadataRetriever, 못 읽으면 0 */
    private fun recDurationMs(f: File): Long {
        var mmr: MediaMetadataRetriever? = null
        return try {
            mmr = MediaMetadataRetriever()
            mmr.setDataSource(f.absolutePath)
            val v = mmr.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)
            (v ?: "").trim().toLongOrNull() ?: 0L
        } catch (t: Throwable) {
            0L
        } finally {
            try { mmr?.release() } catch (t: Throwable) { }
        }
    }

    private fun listRecsNow(): String {
        val arr = JSONArray()
        val files = voiceRecDir().listFiles() ?: return arr.toString()
        val list = files.filter { it.isFile && it.length() > 0L && it.name.lowercase(Locale.ROOT).endsWith(".m4a") }
            .sortedByDescending { it.lastModified() }
        for (f in list) {
            try {
                arr.put(
                    JSONObject().put("name", f.name)
                        .put("size", f.length())
                        .put("durationMs", recDurationMs(f))
                        .put("mtime", f.lastModified())
                )
            } catch (t: Throwable) {
                Log.w(TAG, "녹음 목록 한 건 실패: ${t.message}")
            }
        }
        return arr.toString()
    }

    private fun playRecNow(nameIn: String?): String {
        val name = safeRecName(nameIn) ?: return recErr("bad_name")
        val f = File(voiceRecDir(), name)
        if (!f.exists() || !f.isFile) return recErr("missing")
        stopRecPlayer()
        // 읽어 주기와 겹치지 않게 TTS 를 멈춘다
        try { speakStopSeq.incrementAndGet() } catch (t: Throwable) { }
        try { tts?.stop() } catch (t: Throwable) { }
        return try {
            val p = MediaPlayer()
            p.setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build()
            )
            p.setDataSource(f.absolutePath)
            p.setOnCompletionListener { stopRecPlayer() }
            p.setOnErrorListener { _, _, _ ->
                stopRecPlayer()
                true
            }
            p.prepare()
            p.start()
            recPlayer = p
            recPlayingName = name
            JSONObject().put("ok", true).put("name", name).toString()
        } catch (t: Throwable) {
            Log.w(TAG, "녹음 재생 실패: ${t.message}")
            stopRecPlayer()
            recErr("play:" + (t.message ?: "fail"))
        }
    }

    private fun stopRecPlayer() {
        val p = recPlayer
        recPlayer = null
        recPlayingName = ""
        if (p == null) return
        try { if (p.isPlaying) p.stop() } catch (t: Throwable) { }
        try { p.reset() } catch (t: Throwable) { }
        try { p.release() } catch (t: Throwable) { }
    }

    private fun deleteRecNow(nameIn: String?): Boolean {
        val name = safeRecName(nameIn) ?: return false
        if (recPlayingName == name) stopRecPlayer()
        val f = File(voiceRecDir(), name)
        if (!f.exists()) return false
        return try {
            f.delete()
        } catch (t: Throwable) {
            Log.w(TAG, "녹음 삭제 실패: ${t.message}")
            false
        }
    }

    // =====================================================================
    //  페이지로 보내는 이벤트
    // =====================================================================

    private fun emit(event: String, vararg data: Pair<String, Any?>) {
        /* v322 🔬 진단용 마지막 값 저장 — cueDiag 내용 · silencePause 시각 (읽기 전용) */
        try {
            if (event == "cueDiag") {
                val d = org.json.JSONObject()
                for (p in data) if (p.second != null) d.put(p.first, p.second)
                d.put("n", diagCueCount)
                diagCue = d
            } else if (event == "silencePause") {
                diagSilencePauseAt = SystemClock.uptimeMillis()
            }
        } catch (t: Throwable) { }
        val o = JSONObject()
        try {
            o.put("event", event)
            for (p in data) {
                if (p.second != null) o.put(p.first, p.second)
            }
        } catch (e: Exception) {
            return
        }
        val json = o.toString()
        ui.post {
            try {
                webView.evaluateJavascript(
                    "window.__android&&window.__android._emit(${JSONObject.quote(json)})",
                    null
                )
            } catch (e: Exception) {
                // 무시
            }
        }
    }

    // =====================================================================
    //  기기 안 번역 (ML Kit)
    // =====================================================================

    /**
     * v301: ML Kit TranslateLanguage 는 'zh' 만 지원하고 zh-CN·zh-TW 가 없다.
     *   앱 언어 목록(mm)은 중국어를 zh-CN·zh-TW 로 넘기므로 zh · zh-* (대소문자·_ 포함) 를 모두 'zh' 로 정규화한다.
     *   번체(zh-TW)는 ML Kit 에 별도 번체 모델이 없어 간체(zh) 모델로 처리한다.
     *   그 밖의 태그는 ML Kit 의 기존 별칭 처리(iw→he · in→id · nb→no)를 그대로 쓰도록 fromLanguageTag 에 맡긴다.
     *   미지원 언어(km·lo·mn·my 등 34개)는 null 을 돌려준다.
     *   적용: downloadModel · checkPackStatus · prepareModel · translate(translateText) 전부.
     */
    private fun mlkitLangCode(tag: String?): String? {
        val raw = (tag ?: "").trim().replace('_', '-')
        if (raw.isEmpty()) return null
        val low = raw.lowercase(Locale.ROOT)
        if (low == "zh" || low.startsWith("zh-")) return TranslateLanguage.CHINESE
        return TranslateLanguage.fromLanguageTag(raw)
    }

    private fun translatorFor(src: String, tgt: String): Translator {
        val key = "$src->$tgt"
        translators[key]?.let { return it }
        val options = TranslatorOptions.Builder()
            .setSourceLanguage(src)
            .setTargetLanguage(tgt)
            .build()
        val t = Translation.getClient(options)
        translators[key] = t
        return t
    }

    private fun runTranslate(text: String, src: String, tgt: String, reqId: String) {
        val tr = translatorFor(src, tgt)
        tr.downloadModelIfNeeded(DownloadConditions.Builder().build())
            .addOnSuccessListener {
                tr.translate(text)
                    .addOnSuccessListener { result ->
                        emit("tr", "reqId" to reqId, "text" to result)
                    }
                    .addOnFailureListener { e ->
                        emit("tr", "reqId" to reqId, "error" to (e.message ?: "translate_failed"))
                    }
            }
            .addOnFailureListener { e ->
                emit("tr", "reqId" to reqId, "error" to ("model:" + (e.message ?: "download_failed")))
            }
    }

    /** 언어팩 하나를 받아 둔다. force=false 이면 이번 실행에서 이미 시작/완료한 언어는 건너뛴다. */
    private fun ensurePack(code: String, force: Boolean) {
        if (!force) {
            val st = packState[code]
            if (st == "start" || st == "ready") return
        }
        packState[code] = "start"
        val model = TranslateRemoteModel.Builder(code).build()
        val manager = RemoteModelManager.getInstance()

        manager.isModelDownloaded(model)
            .addOnSuccessListener { downloaded ->
                if (downloaded == true) {
                    packState[code] = "ready"
                    emit("model", "state" to "ready", "lang" to code, "first" to false)
                    return@addOnSuccessListener
                }
                emit("model", "state" to "start", "lang" to code)
                manager.download(model, DownloadConditions.Builder().build())
                    .addOnSuccessListener {
                        packState[code] = "ready"
                        emit("model", "state" to "ready", "lang" to code, "first" to true)
                    }
                    .addOnFailureListener { e ->
                        packState[code] = "failed"
                        emit(
                            "model", "state" to "failed", "lang" to code,
                            "message" to (e.message ?: "download_failed")
                        )
                    }
            }
            .addOnFailureListener { e ->
                packState[code] = "failed"
                emit(
                    "model", "state" to "failed", "lang" to code,
                    "message" to (e.message ?: "check_failed")
                )
            }
    }

    // =====================================================================
    //  읽어 주기 (Android TTS)
    // =====================================================================

    private fun initTts() {
        try {
            tts = TextToSpeech(applicationContext) { status ->
                if (status == TextToSpeech.SUCCESS) {
                    ttsReady = true
                    emit("ttsReady")
                    try {
                        tts?.setSpeechRate(0.9f)
                        tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                            override fun onStart(utteranceId: String?) {
                                // 시작 알림은 쓰지 않는다
                            }

                            override fun onDone(utteranceId: String?) {
                                // v221: synthesizeToFile 합성 완료 신호(syn_...)는 실제 재생이 아니라서 화면에 알리지 않는다
                                if (utteranceId != null && utteranceId.startsWith("syn_")) return
                                abandonDuckFocus()          // v148: 다 읽었으면 배경 음악 음량을 되돌린다
                                endTtsSession()             // v177: 읽기 끝 — 잠시 뒤 마이크를 열어도 된다
                                emit("ttsDone", "id" to utteranceId)
                                scheduleEarphoneWatchdog("ttsDone")   // v230: 화면 꺼짐 중 JS 가 다음 듣기를 못 걸면 1.5초 뒤 깨운다
                            }

                            /* v338 🔇 onStop 누락 보완 — tts.stop()·QUEUE_FLUSH 로 끊긴 발화는 onDone 대신 onStop 만 온다.
                               그때도 자리를 정리하고 ttsDone 을 보내 JS 의 speaking/jbSpeakBusy 가 4~20초 동안 고착되지 않게 한다 */
                            @Deprecated("Deprecated in Java")
                            override fun onStop(utteranceId: String?, interrupted: Boolean) {
                                if (utteranceId != null && utteranceId.startsWith("syn_")) return
                                abandonDuckFocus()
                                endTtsSession()
                                emit("ttsDone", "id" to utteranceId)
                            }

                            @Deprecated("Deprecated in Java")
                            override fun onError(utteranceId: String?) {
                                if (utteranceId != null && utteranceId.startsWith("syn_")) return
                                abandonDuckFocus()
                                endTtsSession()
                                emit("ttsError", "id" to utteranceId, "code" to -1)
                                scheduleEarphoneWatchdog("ttsError")
                            }

                            override fun onError(utteranceId: String?, errorCode: Int) {
                                if (utteranceId != null && utteranceId.startsWith("syn_")) return
                                abandonDuckFocus()
                                endTtsSession()
                                emit("ttsError", "id" to utteranceId, "code" to errorCode)
                                scheduleEarphoneWatchdog("ttsError")
                            }
                        })
                        // v148: 번역기 목소리키우기 — TTS 출력 세션에만 거는 증폭(다른 앱 음악·볼륨은 그대로).
                        //   기기가 지원하지 않으면 조용히 빠진다 (소리는 예전 그대로 나온다).
                        tts?.let { applyLoudness(ttsSessionId(it)) }
                    } catch (e: Exception) {
                        Log.w(TAG, "tts listener: ${e.message}")
                    }
                } else {
                    ttsReady = false
                    Log.w(TAG, "TTS 초기화 실패: $status")
                }
            }
        } catch (e: Exception) {
            ttsReady = false
            Log.w(TAG, "TTS 생성 실패: ${e.message}")
        }
    }

    /**
     * v148: TTS 엔진의 오디오 세션 번호.
     *  · 플랫폼의 getAudioSessionId() 를 리플렉션으로 부른다 — 빌드용 android.jar 스텁에 이 메서드가
     *    빠져 있어도 빌드가 되고, 실기기(API 24+)에서는 그대로 값을 얻는다. 없으면 0(증폭 생략).
     */
    private fun ttsSessionId(engine: TextToSpeech): Int = try {
        val m = TextToSpeech::class.java.getMethod("getAudioSessionId")
        (m.invoke(engine) as? Int) ?: 0
    } catch (e: Exception) {
        0
    }

    /**
     * v148: 번역기 목소리만 더 크게 — TTS 출력 세션에 LoudnessEnhancer 를 건다.
     *  · 세션 단위라 기기 전체 볼륨·다른 앱 음악에는 손대지 않는다 (음악 + 번역기 목소리 공존)
     *  · 기기가 이펙트를 지원하지 않거나 세션이 0 이면 조용히 건너뛴다
     */
    private fun applyLoudness(sessionId: Int) {
        try {
            try { loudness?.release() } catch (e: Exception) { /* 무시 */ }
            loudness = null
            if (sessionId <= 0 || sessionId == AudioManager.ERROR) return   // 아직 세션이 없다 (다음 발화에서 다시 시도)
            val le = LoudnessEnhancer(sessionId)
            le.setTargetGain(TTS_BOOST_MB)
            le.enabled = true
            loudness = le
            Log.i(TAG, "TTS 증폭 켬 +${TTS_BOOST_MB}mB (session=$sessionId)")
        } catch (e: Exception) {
            loudness = null
            Log.w(TAG, "TTS 증폭 실패(무시): ${e.message}")
        }
    }

    /**
     * v197: 자동 대화 모드의 인식기 '띠' 소리 억제 — **아무것도 하지 않는다 (no-op)**.
     *  · v177·v184 는 인식기를 걸기 직전 STREAM_MUSIC·STREAM_SYSTEM·STREAM_NOTIFICATION 음량을
     *    0 으로 내렸다 0.7초 뒤에 되돌렸다.
     *  · 준 제보(2026-12-18 영상 1000031974): 자동모드에서 삼성 미디어 음량 막대가 0 으로 내려갔다
     *    다시 ~60% 로 올라왔다 — 사용자가 듣던 음악·영상이 끊기고, 되돌리는 순간 '음소거' 표시가 뜬다.
     *  · v195 처럼 음량을 아예 건드리지 않는다 — 음량을 읽거나 바꾸는 호출을 하지 않는다.
     *    (인식기 '띠' 소리는 감수하고, 스피커 에코는 ttsEchoCheck 와 화면의 에코 필터가 막는다)
     *  · 부르는 자리는 그대로 둔다 — 다시 필요해지면 여기만 고치면 된다.
     */
    private fun quietRecognizerBeep() {
        // v197: 음량을 건드리지 않는다 (미디어·시스템·알림 스트림 모두 그대로)
    }

    private fun doSpeak(text: String, langTag: String, id: String, duck: Boolean = false) {
        // v177: 읽는 동안은 마이크를 닫아 둔다 — 스피커 소리를 다시 먹어 두 번 말하지 않게
        startTtsSession()
        val engine = tts
        if (engine == null || !ttsReady) {
            endTtsSession()
            emit("ttsError", "id" to id, "code" to -1)
            return
        }
        val tag = if (langTag.isBlank()) "ko-KR" else langTag
        val locale = try {
            Locale.forLanguageTag(tag)
        } catch (e: Exception) {
            Locale.KOREAN
        }
        val res = try {
            engine.setLanguage(locale)
        } catch (e: Exception) {
            TextToSpeech.LANG_NOT_SUPPORTED
        }
        if (res == TextToSpeech.LANG_MISSING_DATA || res == TextToSpeech.LANG_NOT_SUPPORTED) {
            abandonDuckFocus()
            endTtsSession()
            emit("ttsError", "id" to id, "code" to -2, "lang" to tag)
            return
        }
        try {
            engine.setSpeechRate(0.9f)
            // v148: 엔진이 첫 발화 전에는 세션을 0 으로 주기도 해서, 세션이 생긴 뒤 한 번 더 건다
            if (loudness == null) applyLoudness(ttsSessionId(engine))
            // v135: 수동 모드에서는 읽어 주기를 일반 미디어(A2DP)로 보낸다 — 통화 모드가 아니므로
            //   음악이 잠깐 작아졌다가 이어지고, 이어폰에서는 HFP 통화음이 아닌 깨끗한 소리로 나온다.
            //   (자동 대화·AI 음성 대화에서는 마이크 링크를 유지해야 해서 여기서 풀지 않는다)
            if (!btKeepSession) releaseBluetoothMic()
            /* v247 🎧 이어폰 마이크로 듣기(테스트)로 SCO 세션을 유지하는 중에는 읽어 줄 때도 SCO 를 풀지 않는다 — 턴마다 다시 잡다 S1·-90 dB 로 실패하던 문제 */
            if (earphoneMode && !earScoKeep()) releaseBluetoothMic(force = true)     // v230: 읽어 줄 때는 SCO 를 풀어 A2DP 스테레오로
            // v148: 일반 번역 읽기는 포커스를 잡지 않는다 → 이어폰 음악이 그대로 계속 나온다.
            //   여행 비서 AI 설명(duck=true)만 배경 음악을 살짝 숙인다(AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK).
            if (duck) requestDuckFocus() else abandonDuckFocus()
            val params = Bundle()
            params.putString(TextToSpeech.Engine.KEY_PARAM_UTTERANCE_ID, id)
            params.putFloat(TextToSpeech.Engine.KEY_PARAM_VOLUME, 1.0f)   // v148: 목소리 음량 최대
            val r = engine.speak(text, TextToSpeech.QUEUE_FLUSH, params, id)
            if (r != TextToSpeech.SUCCESS) {
                abandonDuckFocus()
                endTtsSession()
                emit("ttsError", "id" to id, "code" to -3)
            }
        } catch (e: Exception) {
            abandonDuckFocus()
            endTtsSession()
            emit("ttsError", "id" to id, "code" to -1)
        }
    }

    /* ==== v221 🎧 이어폰 모드 스테레오 TTS · 🚨 SOS 사이렌 ==== */
    private class WavPcm(val sampleRate: Int, val channels: Int, val pcm: ByteArray)

    private fun parseWav(bytes: ByteArray): WavPcm? {
        if (bytes.size < 44) return null
        if (bytes[0] != 'R'.code.toByte() || bytes[1] != 'I'.code.toByte() ||
            bytes[2] != 'F'.code.toByte() || bytes[3] != 'F'.code.toByte()) return null
        var pos = 12
        var sampleRate = 0
        var channels = 0
        var bits = 0
        var dataOff = -1
        var dataLen = 0
        while (pos + 8 <= bytes.size) {
            val id = String(bytes, pos, 4, Charsets.US_ASCII)
            val sz = (bytes[pos + 4].toInt() and 0xFF) or ((bytes[pos + 5].toInt() and 0xFF) shl 8) or
                ((bytes[pos + 6].toInt() and 0xFF) shl 16) or ((bytes[pos + 7].toInt() and 0xFF) shl 24)
            val body = pos + 8
            if (id == "fmt " && body + 16 <= bytes.size) {
                val fmt = (bytes[body].toInt() and 0xFF) or ((bytes[body + 1].toInt() and 0xFF) shl 8)
                if (fmt != 1) return null                    // PCM 만 지원 (실패 시 일반 TTS 폴백)
                channels = (bytes[body + 2].toInt() and 0xFF) or ((bytes[body + 3].toInt() and 0xFF) shl 8)
                sampleRate = (bytes[body + 4].toInt() and 0xFF) or ((bytes[body + 5].toInt() and 0xFF) shl 8) or
                    ((bytes[body + 6].toInt() and 0xFF) shl 16) or ((bytes[body + 7].toInt() and 0xFF) shl 24)
                bits = (bytes[body + 14].toInt() and 0xFF) or ((bytes[body + 15].toInt() and 0xFF) shl 8)
            } else if (id == "data") {
                dataOff = body
                dataLen = minOf(sz, bytes.size - body)
                break
            }
            if (sz < 0) break
            pos = body + sz + (sz and 1)
        }
        if (dataOff < 0 || sampleRate <= 0 || bits != 16 || (channels != 1 && channels != 2)) return null
        if (dataLen <= 1) return null
        return WavPcm(sampleRate, channels, java.util.Arrays.copyOfRange(bytes, dataOff, dataOff + dataLen))
    }

    private fun waitForWavFile(f: File, timeoutMs: Long): ByteArray? {
        val end = SystemClock.uptimeMillis() + timeoutMs
        var lastSize = -1L
        var stable = 0
        while (SystemClock.uptimeMillis() < end) {
            try {
                if (f.exists() && f.length() > 44) {
                    val len = f.length()
                    if (len == lastSize) {
                        stable++
                        if (stable >= 2) return f.readBytes()
                    } else {
                        lastSize = len
                        stable = 0
                    }
                }
            } catch (t: Throwable) { }
            try { Thread.sleep(40) } catch (e: InterruptedException) { return null }
        }
        return try { if (f.exists() && f.length() > 44) f.readBytes() else null } catch (t: Throwable) { null }
    }

    private fun doSpeakStereo(text: String, langTag: String, id: String, leftVol: Float, rightVol: Float, stopAt: Int) {
        val tDiag0 = SystemClock.uptimeMillis()
        diagSpeakT0 = tDiag0
        diagPlayMs = -1L
        startTtsSession()
        val engine = tts
        if (engine == null || !ttsReady) {
            endTtsSession()
            emit("ttsError", "id" to id, "code" to -1)
            return
        }
        val tag = if (langTag.isBlank()) "ko-KR" else langTag
        val locale = try { Locale.forLanguageTag(tag) } catch (e: Exception) { Locale.KOREAN }
        val res = try { engine.setLanguage(locale) } catch (e: Exception) { TextToSpeech.LANG_NOT_SUPPORTED }
        if (res == TextToSpeech.LANG_MISSING_DATA || res == TextToSpeech.LANG_NOT_SUPPORTED) {
            abandonDuckFocus()
            endTtsSession()
            emit("ttsError", "id" to id, "code" to -2, "lang" to tag)
            return
        }
        try {
            engine.setSpeechRate(0.9f)
            if (loudness == null) applyLoudness(ttsSessionId(engine))
            if (!btKeepSession) releaseBluetoothMic()
            /* v247 🎧 이어폰 마이크로 듣기(테스트)로 SCO 세션을 유지하는 중에는 스테레오 읽기도 SCO 를 풀지 않는다 */
            if (earphoneMode && !earScoKeep()) releaseBluetoothMic(force = true)     // v230: 스테레오 읽기도 SCO 를 풀어 A2DP 스테레오로
            abandonDuckFocus()
            val f = File(cacheDir, "jb_stereo_$id.wav")
            try { if (f.exists()) f.delete() } catch (e: Exception) { }
            val params = Bundle()
            // 합성용 utteranceId 는 syn_ 으로 분리 — onDone 이 실제 재생 전에 화면에 ttsDone 을 보내지 않게
            val synId = "syn_$id"
            params.putString(TextToSpeech.Engine.KEY_PARAM_UTTERANCE_ID, synId)
            val r = engine.synthesizeToFile(text, params, f, synId)
            if (r != TextToSpeech.SUCCESS) {
                Log.w(TAG, "synthesizeToFile 실패($r) → 일반 TTS 폴백")
                emitStereoDiag(false, leftVol, rightVol, SystemClock.uptimeMillis() - tDiag0, -1L)
                doSpeak(text, tag, id, false)
                return
            }
            Thread({
                val bytes = waitForWavFile(f, 3500L)
                val synthMs = SystemClock.uptimeMillis() - tDiag0
                val wav = if (bytes != null) parseWav(bytes) else null
                val ok = if (wav != null && speakStopSeq.get() == stopAt) playStereoWav(wav, leftVol, rightVol, stopAt) else false
                emitStereoDiag(ok, leftVol, rightVol, synthMs, diagPlayMs)
                try { if (f.exists()) f.delete() } catch (e: Exception) { }
                ui.post {
                    if (ok) {
                        abandonDuckFocus()
                        endTtsSession()
                        emit("ttsDone", "id" to id)
                    } else if (speakStopSeq.get() == stopAt) {
                        // WAV 해석·AudioTrack 실패 → 일반 TTS 폴백 (한쪽 귀로라도 들리게)
                        Log.w(TAG, "스테레오 재생 실패 → 일반 TTS 폴백")
                        doSpeak(text, tag, id, false)
                    } else {
                        endTtsSession()
                        emit("ttsDone", "id" to id)
                    }
                }
            }, "jb-stereo-tts").start()
        } catch (e: Exception) {
            abandonDuckFocus()
            endTtsSession()
            emit("ttsError", "id" to id, "code" to -1)
        }
    }

    /** v221: WAV PCM 을 좌(L)·우(R) 볼륨을 각각 곱해 스테레오로 재생한다. AudioTrack.setStereoVolume 도 함께 건다. */
    /** v226: 스테레오 재생 소프트 게인 — 일반 TTS 와 체감 음량을 맞춘다 (1.35배 · 클리핑 클램프) */
    private fun stereoTrackVolumeZero(): Boolean {
        return try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
            am.getStreamVolume(AudioManager.STREAM_MUSIC) <= 0
        } catch (t: Throwable) {
            false
        }
    }

    private fun playStereoWav(wav: WavPcm, leftVol: Float, rightVol: Float, stopAt: Int): Boolean {
        clearCommAudioForStereo()
        val ch = wav.channels
        val bytes = wav.pcm
        val frameBytes = ch * 2
        val frames = bytes.size / frameBytes
        if (frames <= 0) return false
        val out = ShortArray(frames * 2)
        val lv = leftVol.coerceIn(0f, 1f)
        val rv = rightVol.coerceIn(0f, 1f)
        // v226: 소프트 게인 1.35배(클리핑 클램프) — 예전에는 WAV 원음 그대로라 일반 TTS 보다 작게 들렸다
        val gain = STEREO_SOFT_GAIN
        // v320: setStereoVolume() 반환값만 믿지 않고 PCM 16bit 스테레오 L/R 샘플에 gain 을 직접 곱한다
        //   (setStereoVolume 이 SUCCESS 여도 실제로는 좌우를 안 가르는 기기 — Xiaomi Android 13 — 에서 L/R 분리 유지)
        for (i in 0 until frames) {
            val o = i * frameBytes
            val s0 = ((bytes[o + 1].toInt() shl 8) or (bytes[o].toInt() and 0xFF)).toShort()
            val s1 = if (ch == 2) ((bytes[o + 3].toInt() shl 8) or (bytes[o + 2].toInt() and 0xFF)).toShort() else s0
            out[i * 2] = (s0 * gain * lv).toInt().coerceIn(-32768, 32767).toShort()
            out[i * 2 + 1] = (s1 * gain * rv).toInt().coerceIn(-32768, 32767).toShort()
        }
        val minBuf = AudioTrack.getMinBufferSize(wav.sampleRate, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT)
        val bufSize = maxOf(minBuf, out.size * 2)
        val track = try {
            AudioTrack.Builder()
                .setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_MEDIA)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                        .build()
                )
                .setAudioFormat(
                    AudioFormat.Builder()
                        .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                        .setSampleRate(wav.sampleRate)
                        .setChannelMask(AudioFormat.CHANNEL_OUT_STEREO)
                        .build()
                )
                .setBufferSizeInBytes(bufSize)
                .setTransferMode(AudioTrack.MODE_STATIC)
                .build()
        } catch (t: Throwable) {
            Log.w(TAG, "스테레오 AudioTrack 생성 실패: ${t.message}")
            return false
        }
        if (track.state != AudioTrack.STATE_INITIALIZED) {
            try { track.release() } catch (e: Exception) { }
            return false
        }
        stereoTrack = track
        stereoPlaying = true
        try {
            // v226: AudioTrack 전체 음량 1.0 — 기기 기본값이 낮아 소리가 작게 들리지 않게
            try { track.setVolume(1.0f) } catch (t: Throwable) { }
            // v226: 미디어 음량이 0 이면 소리가 안 들린다 — 안내를 띄우고 화면에 알린다
            if (stereoTrackVolumeZero()) {
                Log.w(TAG, "STREAM_MUSIC 볼륨 0 — 이어폰 소리가 들리지 않을 수 있다")
                emit("v226VolZero", "stream" to "music")
                ui.post {
                    try {
                        Toast.makeText(this@MainActivity, "🔊 미디어 음량이 0이에요 — 볼륨을 올려 주세요", Toast.LENGTH_SHORT).show()
                    } catch (t: Throwable) { }
                }
            }
            // v320: 좌우 볼륨은 위 PCM 루프에서 이미 L/R 샘플에 직접 곱했다 — setStereoVolume 에 기대지 않는다
            //   (AudioTrack 기본 좌우는 1.0 — setStereoVolume 을 따로 걸면 두 번 곱해질 수 있어 부르지 않음)
            track.write(out, 0, out.size)
            diagNotePauseDelay()
            if (diagSpeakT0 > 0L) diagPlayMs = SystemClock.uptimeMillis() - diagSpeakT0
            track.play()
            val durMs = frames * 1000L / wav.sampleRate
            val end = SystemClock.uptimeMillis() + durMs + 250L
            while (SystemClock.uptimeMillis() < end) {
                if (speakStopSeq.get() != stopAt) break
                if (!stereoPlaying) break
                try { Thread.sleep(40) } catch (e: InterruptedException) { break }
            }
            try { track.stop() } catch (e: Exception) { }
            return true
        } catch (t: Throwable) {
            Log.w(TAG, "스테레오 재생 실패: ${t.message}")
            return false
        } finally {
            stereoPlaying = false
            if (stereoTrack === track) stereoTrack = null
            try { track.release() } catch (e: Exception) { }
        }
    }

    private fun stopStereoPlayback() {
        stereoPlaying = false
        try { stereoTrack?.stop() } catch (e: Exception) { }
    }

    /**
     * v321 🎧 스테레오(USAGE_MEDIA) 재생 직전 — 통신 장치(SCO/BLE)나 MODE_IN_COMMUNICATION 이 남아 있으면 정리한다.
     *  · Android 13 BT 이어폰은 통화 모드가 열려 있으면 모든 오디오를 모노·저음질(8/16kHz)로 다운믹스해
     *    음성이 깨지고 L/R 스테레오·띵 알림음이 합쳐진다.
     *  · btKeepSession(AI 음성 대화) · earScoKeep(핸즈프리 주머니 모드 SCO 마이크)는 스스로 SCO 를 쓰므로 건드리지 않는다.
     */
    private fun clearCommAudioForStereo() {
        val tDiag0 = SystemClock.uptimeMillis()
        try {
            if (btKeepSession || earScoKeep()) return
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
            val scoOpen = isBluetoothCommOpen(am)
            val commMode = am.mode == AudioManager.MODE_IN_COMMUNICATION
            if (!scoOpen && !commMode) return
            amTrack("clearCommAudio", "devClr")
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                try { am.clearCommunicationDevice() } catch (t: Throwable) { }
            }
            amTrack("clearCommAudio", "scoOff")
            @Suppress("DEPRECATION")
            try { am.stopBluetoothSco() } catch (t: Throwable) { }
            @Suppress("DEPRECATION")
            try { am.isBluetoothScoOn = false } catch (t: Throwable) { }
            amTrack("clearCommAudio", "m0")
            am.mode = AudioManager.MODE_NORMAL
            Log.i(TAG, "v321 스테레오 재생 전 통화(SCO) 장치 정리 → USAGE_MEDIA 재생")
            try { Thread.sleep(40) } catch (t: InterruptedException) { }
        } catch (e: Exception) {
            Log.w(TAG, "v321 통화 장치 정리 실패: ${e.message}")
        } finally {
            try { diagLastClearMs = SystemClock.uptimeMillis() - tDiag0 } catch (t: Throwable) { }
        }
    }

    /** v326 🛡️ 자동 모드(noSco1) 중 통화 라우팅(SCO · MODE_IN_COMMUNICATION)이 다시 켜져 있으면 정리한다
     *   · 준 제보(2026-12-23): 자동 대화 + A2DP 에서 대기 멜로디가 스테레오↔모노로 왔다 갔다 · 진단값 noSco1 인데 commDev=7 mode=3 scoOn1
     *   · autoStereoNoSco 가 켜져 있는 동안 1초마다(setAutoStereoMode) + 대기 진입· 안내·Speak 큐·장치 변화 때 확인한다
     *   · btKeepSession(핸즈프리 주머니 모드 등) · earScoKeep 이면 건드리지 않는다 */
    @Suppress("DEPRECATION")
    private fun autoScoGuardTick(reason: String) {
        if (!autoStereoNoSco) return
        try {
            /* v328: noSco1 인 자동 대화에서는 btKeepSession · earScoKeep 어느 것도 SCO 를 허용하지 않는다 (earScoKeep 는 noSco 면 이미 false) */
            if (earScoKeep()) return
            /* v330 🎧 자동+이어폰 MediaSession 포커스 재확인 — setBluetoothKeep(false) 등이 반납했거나 시스템이 뺏었으면 다시 잡는다 (통화 중에는 건드리지 않는다) */
            try {
                val amF = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
                val inCall = earphonePausedByCall || amF?.mode == AudioManager.MODE_IN_CALL || amF?.mode == AudioManager.MODE_IN_COMMUNICATION
                if (autoMediaSession != null && focusKind != 3 && !earphoneMode && !btKeepSession && !inCall) requestAudioFocus(3)
            } catch (t: Throwable) { }
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
            amObserve(am, "guard")
            val scoOpen = isBluetoothCommOpen(am)
            val commMode = am.mode == AudioManager.MODE_IN_COMMUNICATION
            val scoOn = try { am.isBluetoothScoOn } catch (t: Throwable) { false }
            val commDev = try { if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) am.communicationDevice else null } catch (t: Throwable) { null }
            if (!scoOpen && !commMode && !scoOn && commDev == null) return
            /* v330 🔎 SCO 가 켜진 호출원 기록 — 정리 직전 마지막 호출(amLast)이 가드가 아니면 그 호출을 amScoSrc 로 남긴다 */
            val srcBefore = amCallLast
            if (srcBefore.isNotEmpty() && !srcBefore.startsWith("autoScoGuard")) amScoSrc = srcBefore
            amScoGuardN++
            Log.i(TAG, "v326 autoScoGuard($reason) — noSco1 인데 통화 라우팅 남음(sco=$scoOpen mode=${am.mode} scoOn=$scoOn commDev=${commDev?.type} src=$srcBefore) → 정리")
            /* v330: 정리 뒤에도 남아 있으면(시스템이 곧바로 되돌리는 기기) 같은 틱에서 한 번 더 정리한다 */
            var pass = 0
            while (pass < 2) {
                pass++
                amTrack("autoScoGuard", "devClr")
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    try { am.clearCommunicationDevice() } catch (t: Throwable) { }
                }
                amTrack("autoScoGuard", "scoOff")
                try { am.stopBluetoothSco() } catch (t: Throwable) { }
                try { am.isBluetoothScoOn = false } catch (t: Throwable) { }
                amTrack("autoScoGuard", "m0")
                try { am.mode = AudioManager.MODE_NORMAL } catch (t: Throwable) { }
                val stillSco = try { am.isBluetoothScoOn } catch (t: Throwable) { false }
                val stillDev = try { if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) am.communicationDevice else null } catch (t: Throwable) { null }
                if (!stillSco && stillDev == null && am.mode != AudioManager.MODE_IN_COMMUNICATION) break
                if (pass == 1) amScoGuardRetry++
            }
        } catch (t: Throwable) { }
    }

    /** v326 🛡️ 장치 변화(AudioDeviceCallback) 때 noSco 안전장치를 UI 스레드에서 한 번 돌린다 */
    private fun autoScoGuardSoon(reason: String) {
        try { if (autoStereoNoSco) ui.post { try { autoScoGuardTick(reason) } catch (t: Throwable) { } } } catch (t: Throwable) { }
    }

    /** v322 🔬 silencePause → 다음 스테레오 안내 재생(play 직전)까지 걸린 ms — "3초 텀" 정체 확인 */
    private fun diagNotePauseDelay() {
        try {
            val at = diagSilencePauseAt
            if (at <= 0L) return
            diagSilencePauseAt = 0L
            val d = SystemClock.uptimeMillis() - at
            if (d >= 0L && d <= 20000L) diagPauseDelayMs = d
        } catch (t: Throwable) { }
    }

    /** v322 🔬 마지막 stereoDiag 저장·전달 — ok · mode · gain · lv · rv · ms(재생 직전까지) · synthMs(synthesizeToFile~WAV) · clearMs */
    private fun emitStereoDiag(ok: Boolean, lv: Float, rv: Float, synthMs: Long, playMs: Long) {
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            val modeNow = am?.mode ?: -1
            val o = org.json.JSONObject()
            o.put("ok", ok).put("mode", modeNow).put("gain", STEREO_SOFT_GAIN.toDouble())
            o.put("lv", lv.toDouble()).put("rv", rv.toDouble())
            o.put("ms", playMs).put("synthMs", synthMs).put("clearMs", diagLastClearMs)
            o.put("route", routeClassNow())
            diagStereo = o
            emit("stereoDiag", "ok" to ok, "mode" to modeNow, "gain" to STEREO_SOFT_GAIN.toDouble(),
                "lv" to lv.toDouble(), "rv" to rv.toDouble(), "ms" to playMs, "synthMs" to synthMs, "clearMs" to diagLastClearMs)
        } catch (t: Throwable) { }
    }

    /* ==== v230 🔔 이어폰 턴 알림음 — 화면을 보지 않아도 차례를 귀로 구분한다 ====
       · 내 언어(sl) 턴 → 낮고 부드러운 1음 "딩~" (440Hz · 220ms)
       · 상대 언어(tl) 턴 → 밝고 경퀘한 2음 "딩동!" (660Hz → 880Hz)
       짧은 사인파를 AudioTrack(USAGE_MEDIA · CONTENT_TYPE_SONIFICATION) 로 직접 재생한다 */
    private fun stopEarCue() {
        earCueGen++
        earCuePlaying = false
        try { earCueTrack?.stop() } catch (e: Exception) { }
        try { earCueThread?.interrupt() } catch (e: Exception) { }
        earCueThread = null
    }

    private fun playEarCue(otherTurn: Boolean, side: String = "both") {
        stopEarCue()
        diagCueCount++
        /* v321: 자동 스테레오 재생 직전 남아 있는 통화(SCO) 장치를 정리 → USAGE_MEDIA 로 깔끔하게 재생 (주머니 모드는 유지) */
        clearCommAudioForStereo()
        val myGen = earCueGen
        earCuePlaying = true
        val th = Thread({
            val rate = 44100
            val parts: List<Pair<Double, Int>> = if (otherTurn)
                listOf(660.0 to 120, 0.0 to 60, 880.0 to 170)
            else
                listOf(440.0 to 220)
            val total = parts.sumOf { it.second } * rate / 1000
            val mono = ShortArray(total)
            var pos = 0
            for ((freq, ms) in parts) {
                val n = ms * rate / 1000
                if (freq > 0.0) {
                    val amp = if (otherTurn) 0.26 else 0.20
                    val fade = rate * 12 / 1000          // 12ms 페이드 인/아웃 — 딸깝 소리 없이 부드럽게
                    for (i in 0 until n) {
                        val env = when {
                            i < fade -> i.toDouble() / fade
                            i > n - fade -> (n - i).toDouble() / fade
                            else -> 1.0
                        }
                        val v = Math.sin(2.0 * Math.PI * freq * i / rate) * amp * env * 32767.0
                        mono[pos + i] = v.toInt().coerceIn(-32768, 32767).toShort()
                    }
                }
                pos += n
            }
            /* v318 🎧 L/R 패닝 — 차례 쪽 귀에만: L 이면 왼쪽만 · R 이면 오른쪽만 · both 면 양쪽 같은 소리 (인터리브 스테레오 PCM) */
            val pcm = ShortArray(total * 2)
            val useL = (side != "R")
            val useR = (side != "L")
            for (i in 0 until total) {
                val v = mono[i]
                pcm[i * 2] = if (useL) v else 0
                pcm[i * 2 + 1] = if (useR) v else 0
            }
            var track: AudioTrack? = null
            try {
                val minBuf = AudioTrack.getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT)
                val bufSize = maxOf(minBuf, pcm.size * 2)
                val t = AudioTrack.Builder()
                    .setAudioAttributes(
                        AudioAttributes.Builder()
                            .setUsage(AudioAttributes.USAGE_MEDIA)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                            .build()
                    )
                    .setAudioFormat(
                        AudioFormat.Builder()
                            .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                            .setSampleRate(rate)
                            .setChannelMask(AudioFormat.CHANNEL_OUT_STEREO)
                            .build()
                    )
                    .setBufferSizeInBytes(bufSize)
                    .setTransferMode(AudioTrack.MODE_STATIC)
                    .build()
                if (t.state != AudioTrack.STATE_INITIALIZED) {
                    Log.w(TAG, "v320 턴 알림음 AudioTrack 초기화 실패 (state=${t.state}, side=$side)")
                    emit("cueDiag", "ok" to false, "stage" to "init", "state" to t.state, "side" to side)
                    try { t.release() } catch (e: Exception) { }
                    return@Thread
                }
                track = t
                earCueTrack = t
                try { t.setVolume(1.0f) } catch (e: Exception) { }
                val wr = try { t.write(pcm, 0, pcm.size) } catch (e: Exception) {
                    Log.w(TAG, "v320 턴 알림음 write 예외: ${e.message}")
                    emit("cueDiag", "ok" to false, "stage" to "write", "side" to side, "err" to (e.message ?: ""))
                    -1
                }
                if (wr < 0) {
                    Log.w(TAG, "v320 턴 알림음 write 실패 (wr=$wr, side=$side)")
                    emit("cueDiag", "ok" to false, "stage" to "write", "wr" to wr, "side" to side)
                    return@Thread
                }
                try {
                    t.play()
                } catch (e: Exception) {
                    Log.w(TAG, "v320 턴 알림음 play 예외: ${e.message}")
                    emit("cueDiag", "ok" to false, "stage" to "play", "side" to side, "err" to (e.message ?: ""))
                    return@Thread
                }
                Log.i(TAG, "v320 턴 알림음 재생 시작 (side=$side, other=$otherTurn)")
                emit("cueDiag", "ok" to true, "side" to side)
                val durMs = total * 1000L / rate + 80L
                val end = SystemClock.uptimeMillis() + durMs
                while (earCuePlaying && SystemClock.uptimeMillis() < end) {
                    try { Thread.sleep(20) } catch (e: InterruptedException) { break }
                }
                try { t.stop() } catch (e: Exception) { }
            } catch (t: Throwable) {
                Log.w(TAG, "v230 턴 알림음 재생 실패: ${t.message}")
            } finally {
                if (earCueTrack === track) earCueTrack = null
                try { track?.release() } catch (e: Exception) { }
                /* v254: 이 스레드가 아직 최신 알림음일 때만 끈다 — 새 알림음이 바꿔 단 earCuePlaying 을 덮어쓰지 않게 */
                if (earCueGen == myGen) earCuePlaying = false
            }
        }, "jb-ear-cue")
        earCueThread = th
        th.start()
    }

    /* ==== v325 🎵 모노 대기 음악 · 대기 안내 · Speak 큐 (양쪽 귀 공통 · 미리 합성한 소리) ==== */
    private val V325_LANGS = arrayOf("ko", "en", "ja", "zh", "th", "vi", "es")
    /** 언어 코드 정규화 — 7개 국어 밖이면 en 폴백 (Turn · 영어 안내) */
    private fun v325Lang(langCode: String): String {
        val b = (langCode ?: "").trim().lowercase().split('-', '_')[0]
        return if (b in V325_LANGS) b else "en"
    }
    /** v325 🎤 Speak 큐 — 한국어 차례는 「차례」, 그 밖 언어는 「Turn」 폴백 (아주 짧은 미리 합성 소리) */
    private fun v325CueRes(lc: String): Int = if (lc == "ko") R.raw.jb_sc_ko else R.raw.jb_sc_en
    private fun v325GuideEarRes(lc: String): Int = when (lc) {
        "ko" -> R.raw.jb_pg_ear_ko
        "ja" -> R.raw.jb_pg_ear_ja
        "zh" -> R.raw.jb_pg_ear_zh
        "th" -> R.raw.jb_pg_ear_th
        "vi" -> R.raw.jb_pg_ear_vi
        "es" -> R.raw.jb_pg_ear_es
        else -> R.raw.jb_pg_ear_en
    }
    private fun v325GuideNoRes(lc: String): Int = when (lc) {
        "ko" -> R.raw.jb_pg_no_ko
        "ja" -> R.raw.jb_pg_no_ja
        "zh" -> R.raw.jb_pg_no_zh
        "th" -> R.raw.jb_pg_no_th
        "vi" -> R.raw.jb_pg_no_vi
        "es" -> R.raw.jb_pg_no_es
        else -> R.raw.jb_pg_no_en
    }
    private fun clipFor(resId: Int): WavPcm? {
        synchronized(clipCacheLock) { if (clipCache.containsKey(resId)) return clipCache[resId] }
        val w = try {
            val bytes = resources.openRawResource(resId).use { it.readBytes() }
            parseWav(bytes)
        } catch (t: Throwable) {
            Log.w(TAG, "v325 클립 읽기 실패 res=$resId: ${t.message}")
            null
        }
        synchronized(clipCacheLock) { clipCache[resId] = w }
        return w
    }
    private fun framesDurMs(wav: WavPcm): Long {
        val frameBytes = wav.channels * 2
        val frames = wav.pcm.size / frameBytes
        return if (frames <= 0 || wav.sampleRate <= 0) 0L else frames * 1000L / wav.sampleRate
    }
    private fun ensurePauseMusic(): MediaPlayer? {
        pauseMusic?.let { return it }
        synchronized(pauseMusicLock) {
            pauseMusic?.let { return it }
            return try {
                val attrs = AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                    .build()
                val mp = MediaPlayer.create(this, R.raw.jb_pause_jingle, attrs, AudioManager.AUDIO_SESSION_ID_GENERATE) ?: return null
                mp.isLooping = true
                mp.setVolume(PAUSE_MUSIC_VOL, PAUSE_MUSIC_VOL)
                pauseMusic = mp
                mp
            } catch (t: Throwable) {
                Log.w(TAG, "v325 대기 멜로디 준비 실패: ${t.message}")
                null
            }
        }
    }
    private fun startPauseMusicNow() {
        try {
            val mp = ensurePauseMusic() ?: return
            mp.setVolume(PAUSE_MUSIC_VOL, PAUSE_MUSIC_VOL)
            if (mp.isPlaying) {
                try { mp.seekTo(0) } catch (t: Throwable) { }
            } else {
                mp.start()
            }
            diagNotePauseDelay()
            Log.i(TAG, "v325 대기 멜로디 시작 (vol=$PAUSE_MUSIC_VOL)")
        } catch (t: Throwable) { Log.w(TAG, "v325 대기 멜로디 시작 실패: ${t.message}") }
    }
    private fun duckPauseMusic(on: Boolean) {
        try {
            val mp = pauseMusic ?: return
            val v = if (on) PAUSE_MUSIC_DUCK else PAUSE_MUSIC_VOL
            mp.setVolume(v, v)
            Log.i(TAG, "v325 대기 멜로디 음량 " + (if (on) "낮춤" else "복귀") + " ($v)")
        } catch (t: Throwable) { }
    }
    private fun stopPauseMusicNow() {
        try {
            val mp = pauseMusic ?: return
            if (mp.isPlaying) { try { mp.pause() } catch (t: Throwable) { } }
            try { mp.seekTo(0) } catch (t: Throwable) { }
            try { mp.setVolume(PAUSE_MUSIC_VOL, PAUSE_MUSIC_VOL) } catch (t: Throwable) { }
        } catch (t: Throwable) { }
    }
    private fun stopVoiceClipNow() {
        synchronized(voiceClipLock) { stopVoiceClipLocked() }
    }
    /** v336: pauseBegin 대기 안내 클립(7개 국어 ear/no)인지 — 재개 때 안내 멘트만 멈추고 Speak 큐(「차례」/「Turn」)는 건드리지 않는다 */
    private fun isPauseGuideRes(id: Int): Boolean = when (id) {
        R.raw.jb_pg_ear_ko, R.raw.jb_pg_ear_en, R.raw.jb_pg_ear_ja, R.raw.jb_pg_ear_zh, R.raw.jb_pg_ear_th, R.raw.jb_pg_ear_vi, R.raw.jb_pg_ear_es,
        R.raw.jb_pg_no_ko, R.raw.jb_pg_no_en, R.raw.jb_pg_no_ja, R.raw.jb_pg_no_zh, R.raw.jb_pg_no_th, R.raw.jb_pg_no_vi, R.raw.jb_pg_no_es -> true
        else -> false
    }
    private fun stopPauseGuideClipNow() {
        synchronized(voiceClipLock) { if (voiceClipPauseGuide) stopVoiceClipLocked() }
    }
    /** v326: 재생 중인 안내·Speak 큐 클립을 즉시 멈춘다 — 캐시한 MediaPlayer 는 버리지 않고 pause + 처음 위치로 (다음 재생에 재사용) */
    private fun stopVoiceClipLocked() {
        voiceClipGen++
        voiceClipOnEnd = null
        voiceClipPauseGuide = false
        val mp = voiceClipPlayer
        voiceClipPlayer = null
        if (mp != null) {
            try { if (mp.isPlaying) mp.pause() } catch (t: Throwable) { }
            try { mp.seekTo(0) } catch (t: Throwable) { }
        }
    }
    /** v326: 앱을 닫을 때 캐시해 둔 클립 MediaPlayer 를 모두 놓는다 */
    private fun releaseVoiceClipPlayers() {
        synchronized(voiceClipLock) {
            voiceClipGen++
            voiceClipOnEnd = null
            voiceClipPauseGuide = false
            voiceClipPlayer = null
            for ((_, mp) in clipPlayers) { try { mp.setOnCompletionListener(null); mp.release() } catch (t: Throwable) { } }
            clipPlayers.clear()
        }
    }
    /**
     * v326 🎤 리소스별 MediaPlayer 를 한 번만 만들어 prepare 상태로 캐시한다 (준비 안 된 리소스는 이때 생성).
     *  · 이 폰에서 AudioTrack(MODE_STATIC · USAGE_MEDIA) 재생은 무음이었고, 멜로디(MediaPlayer · USAGE_MEDIA) 와 TTS 는 잘 들렸다.
     *  · 그래서 안내·Speak 큐도 멜로디와 같은 USAGE_MEDIA + CONTENT_TYPE_MUSIC 경로로 재생한다.
     *  · 준비 실패면 null — playSpeakCue 는 0(→ JS TTS 폴백), pauseBegin 은 false(→ JS commonGuide 폴백).
     */
    private fun ensureClipPlayer(resId: Int): MediaPlayer? {
        synchronized(voiceClipLock) { clipPlayers[resId]?.let { return it } }
        val mp = try {
            val attrs = AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                .build()
            MediaPlayer.create(this, resId, attrs, AudioManager.AUDIO_SESSION_ID_GENERATE)
        } catch (t: Throwable) {
            Log.w(TAG, "v326 클립 MediaPlayer 준비 실패 res=$resId: ${t.message}")
            null
        } ?: run {
            Log.w(TAG, "v326 클립 MediaPlayer 준비 실패 res=$resId: null")
            return null
        }
        synchronized(voiceClipLock) {
            val ex = clipPlayers[resId]
            if (ex != null) { try { mp.release() } catch (t: Throwable) { }; return ex }
            clipPlayers[resId] = mp
        }
        val d = try { mp.duration } catch (t: Throwable) { -1 }
        Log.i(TAG, "v326 클립 MediaPlayer 준비 res=$resId dur=${d}ms")
        return mp
    }
    /** v326 🎤 캐시한 MediaPlayer 로 클립을 즉시 재생. 돌려주는 값 = 길이 ms (0 = 실패) */
    private fun playVoiceClipNow(resId: Int, gain: Float, onEnd: (() -> Unit)?): Long {
        val mp = ensureClipPlayer(resId) ?: return 0L
        val gen = synchronized(voiceClipLock) {
            stopVoiceClipLocked()                  // 앞 클립이 남아 있으면 pause + 처음으로
            voiceClipGen++
            voiceClipPlayer = mp
            voiceClipOnEnd = onEnd
            voiceClipPauseGuide = isPauseGuideRes(resId)   // v336: 대기 안내만 pauseEnd 가 따로 멈출 수 있게
            voiceClipGen
        }
        val durMp = try { mp.duration.toLong() } catch (t: Throwable) { -1L }
        val dur = if (durMp > 0L) durMp else (clipFor(resId)?.let { framesDurMs(it) } ?: 0L)
        try {
            mp.setVolume(gain, gain)
            mp.setOnCompletionListener { onVoiceClipDone(gen) }
            mp.setOnErrorListener { _, what, extra ->
                Log.w(TAG, "v326 클립 MediaPlayer 오류 res=$resId what=$what extra=$extra")
                onVoiceClipDone(gen)
                true
            }
            try { mp.seekTo(0) } catch (t: Throwable) { }
            mp.start()
            Log.i(TAG, "v326 클립 재생(MediaPlayer) res=$resId dur=${dur}ms gain=$gain")
        } catch (t: Throwable) {
            Log.w(TAG, "v326 클립 재생 실패 res=$resId: ${t.message}")
            synchronized(voiceClipLock) {
                if (voiceClipPlayer === mp && voiceClipGen == gen) { voiceClipPlayer = null; voiceClipOnEnd = null; voiceClipPauseGuide = false }
            }
            return 0L
        }
        return dur
    }
    /** v326 🎤 클립이 끝났을 때(완료·오류) — 지금 세대일 때만 정리하고 onEnd(멜로디 음량 복귀 등)를 부른다 */
    private fun onVoiceClipDone(gen: Int) {
        var cb: (() -> Unit)? = null
        synchronized(voiceClipLock) {
            if (gen != voiceClipGen) return
            voiceClipPlayer = null
            cb = voiceClipOnEnd
            voiceClipOnEnd = null
        }
        val c = cb ?: return
        ui.post { try { c.invoke() } catch (t: Throwable) { } }
    }

    /** v221: 🚨 SOS 경보 사이렌 — 알람 최대 볼륨, 1900Hz↔2700Hz 고음 반복 (사용자가 PIN 으로 끌 때까지 계속) */
    private fun sirenStart() {
        if (sirenOn) return
        sirenOn = true
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            if (am != null) {
                val max = am.getStreamMaxVolume(AudioManager.STREAM_ALARM)
                sirenPrevAlarmVol = am.getStreamVolume(AudioManager.STREAM_ALARM)
                am.setStreamVolume(AudioManager.STREAM_ALARM, max, 0)
                Log.i(TAG, "SOS 사이렌 시작 — 알람 볼륨 $sirenPrevAlarmVol → $max")
            }
        } catch (t: Throwable) {
            Log.w(TAG, "사이렌 볼륨 설정 실패: ${t.message}")
        }
        val th = Thread({
            var track: AudioTrack? = null
            try {
                val rate = 44100
                val chunk = 2205                         // 50ms
                val minBuf = AudioTrack.getMinBufferSize(rate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
                val bufSize = maxOf(minBuf * 2, chunk * 2 * 4)
                val t = AudioTrack.Builder()
                    .setAudioAttributes(
                        AudioAttributes.Builder()
                            .setUsage(AudioAttributes.USAGE_ALARM)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                            .build()
                    )
                    .setAudioFormat(
                        AudioFormat.Builder()
                            .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                            .setSampleRate(rate)
                            .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                            .build()
                    )
                    .setBufferSizeInBytes(bufSize)
                    .setTransferMode(AudioTrack.MODE_STREAM)
                    .build()
                if (t.state != AudioTrack.STATE_INITIALIZED) {
                    try { t.release() } catch (e: Exception) { }
                    return@Thread
                }
                track = t
                sirenTrack = t
                t.setVolume(1.0f)
                t.play()
                val chunkShorts = ShortArray(chunk)
                var phase = 0.0
                val started = SystemClock.uptimeMillis()
                while (sirenOn && !Thread.currentThread().isInterrupted) {
                    val mod = (SystemClock.uptimeMillis() - started) % 700L
                    val freq = if (mod < 350L) 1900.0 else 2700.0
                    for (i in 0 until chunk) {
                        val v = Math.sin(2.0 * Math.PI * freq * phase / rate) * 30000.0
                        chunkShorts[i] = v.toInt().coerceIn(-32768, 32767).toShort()
                        phase += 1.0
                    }
                    val w = try { t.write(chunkShorts, 0, chunk) } catch (e: Exception) { -1 }
                    if (w < 0) break
                }
            } catch (t: Throwable) {
                Log.w(TAG, "사이렌 재생 오류: ${t.message}")
            } finally {
                try { track?.stop() } catch (e: Exception) { }
                try { track?.release() } catch (e: Exception) { }
                if (sirenTrack === track) sirenTrack = null
            }
        }, "jb-sos-siren")
        sirenThread = th
        th.start()
    }

    private fun sirenStop() {
        val was = sirenOn
        sirenOn = false
        try { sirenTrack?.stop() } catch (e: Exception) { }
        try { sirenTrack?.release() } catch (e: Exception) { }
        sirenTrack = null
        val th = sirenThread
        sirenThread = null
        try { th?.interrupt() } catch (e: Exception) { }
        try { th?.join(300) } catch (e: Exception) { }
        try {
            if (sirenPrevAlarmVol >= 0) {
                val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
                am?.setStreamVolume(AudioManager.STREAM_ALARM, sirenPrevAlarmVol, 0)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "사이렌 볼륨 복원 실패: ${t.message}")
        }
        sirenPrevAlarmVol = -1
        if (was) Log.i(TAG, "SOS 사이렌 중지")
    }

    // =====================================================================
    //  음성인식 — 1순위 whisper.cpp (기기 안 100%), 2순위 Android SpeechRecognizer
    // =====================================================================

    private fun beginListen(langTag: String, continuing: Boolean, wantInterim: Boolean, tries: Int = 0) {
        // v328 🛡️ 자동 모드(noSco1) — 듣기 시작 전에 남아 있는 통화 라우팅(SCO·모드3)을 한 번 더 정리
        if (autoStereoNoSco) { try { autoScoGuardSoon("beginListen") } catch (t: Throwable) { } }
        // v237 📞 통화 중에는 이어폰 모드 듣기를 시작하지 않는다
        if (earphoneMode && earphonePausedByCall) return
        if (!hasMic()) {
            askMicIfNeeded()
            emit("srError", "code" to "not-allowed", "message" to "permission")
            return
        }
        // v177: 읽어 주는 중이거나 읽은 직후 잔향이면 그만큼 기다렸다가 듣기를 건다 (스피커 에코 차단)
        //  · v180: 읽는 중에는 절대 열지 않는다 — 250ms 씩 최대 10초까지 다시 본다
        //    (그래도 안 끝나면 이번 시작은 버린다 · 화면이 곧 다시 요청한다)
        //  · 기다리는 사이 새 듣기 요청·중지가 오면 이 요청은 버린다 (listenReqSeq)
        val seq = listenReqSeq
        cancelEarphoneWatchdog()          // v230: 새 듣기 요청이 들어왔으니 워치독을 끈다
        if (ttsBusy) {
            if (tries >= 40) return          // 10초 넘게 읽는 중이면 이번 요청은 버린다 (읽는 중에 마이크를 열지 않는다)
            ui.postDelayed({
                if (seq == listenReqSeq) beginListen(langTag, continuing, wantInterim, tries + 1)
            }, 250L)
            return
        }
        /* v327 🎧 자동 대화 + 이어폰(autoStereoNoSco) = 600ms · 핸즈프리(earphoneMode) 250ms · 스피커(에코) 1500ms 유지 */
        val ttsGapMs = if (earphoneMode) EARPHONE_TTS_MIC_GAP_MS else if (autoStereoNoSco) AUTO_EAR_TTS_MIC_GAP_MS else TTS_MIC_GAP_MS
        val gapLeft = ttsGapMs - (SystemClock.uptimeMillis() - ttsEndedAt)
        if (gapLeft > 0 && tries < 12) {
            ui.postDelayed({
                if (seq == listenReqSeq) beginListen(langTag, continuing, wantInterim, tries + 1)
            }, gapLeft)
            return
        }


        srGeneration++
        val gen = srGeneration
        srLangTag = if (langTag.isBlank()) "ko-KR" else langTag
        // v135: 이어폰 마이크는 '듣는 동안'에만 켠다 — 여기서 라우팅을 걸고(MODE_IN_COMMUNICATION + SCO),
        //   듣기가 끝나면 onEnd/onError/cancelListening 에서 바로 풀어(MODE_NORMAL) 이어폰 음악이 다시 나온다.
        /* v323 🎧 자동 모드(A2DP 스테레오) — SCO 를 전혀 쓰지 않으므로 SCO 링크 대기(waitForBluetoothCommLink)도 건너뛰고 즉시 폰 마이크로 듣는다 */
        val autoNoScoNow = autoStereoNoSco
        acquireBluetoothMic()
        // v148: 수동 모드에서는 오디오 포커스를 잡지 않는다 — 예전에는 듣는 동안 '일시 전용(EXCLUSIVE)' 포커스로
        //   로 음악을 멈줔는데, 준 요청(2026-12-16)으로 "번역하는 동안 음악이 계속 나오게" 바꿨다.
        //   (자동 대화·AI 음성 대화는 setBluetoothKeep(true) 가 상시 포커스를 맡는다)

        // v143: 이번에 이어폰 마이크를 '새로' 켰으면(cold start) 실제 블루투스 통화(SCO) 링크가
        //   열릴 때까지 기다린 뒤에 '듣는 중'을 켠다. 예전에는 링크가 열리기 전에 듣기를 걸어
        //   이어폰에서 앞 소리 몇 단어가 잘려 나갔다. 이미 열려 있던 턴(자동 대화 이어 듣기)은 기다리지 않는다.
        if (!autoNoScoNow && btColdStart && WhisperSpeech.bluetoothMic) {
            Log.i(TAG, "이어폰 마이크 새로 켬 → SCO 링크를 기다린 뒤 듣기 시작")
            Thread({
                waitForBluetoothCommLink(BT_SCO_WAIT_MS)
                try {
                    Thread.sleep(BT_STABILIZE_MS)       // 링크가 붙은 뒤 한 번 더 쉬어 간다
                } catch (e: InterruptedException) {
                    return@Thread
                }
                ui.post {
                    if (gen != srGeneration) return@post   // 그사이 취소·새 듣기 → 버린다
                    startListenNow(gen, langTag, continuing, wantInterim)
                }
            }, "bt-sco-wait").start()
            return
        }

        startListenNow(gen, langTag, continuing, wantInterim)
    }

    /**
     * v143: 실제로 듣기를 거는 자리. 이어폰 마이크가 확실히 열린 뒤에만 불리므로
     * 화면의 `🎙️ 듣는 중` 표시와 인식 시작이 동시에 이뤄진다.
     */
    private fun startListenNow(gen: Int, langTag: String, continuing: Boolean, wantInterim: Boolean) {
        if (gen != srGeneration) return
        // 페이지 버튼이 바로 '듣고 있어요' 로 바뀌도록 시작을 먼저 알린다
        emit("srStart")
        srActive = true          // v177: 지금 듣기가 실제로 걸려 있는지 (읽기가 시작되면 닫는다)

        // ==== v201 ⚡ 무음 고성능 마이크(Deepgram Nova-3) 우선 — tests/v201_deepgram_mic.py 가 이 순서를 검사한다 ====
        //  준 요청(2026-12-18): "삼성에서 '띠리띡' 소리·음량 바 없이, 여러 나라 말을 빠르고 정확하게"
        //   · 설정(⚙️)이 켜져 있고 키가 있고 인터넷이 되면 구글 인식기를 **아예 걸지 않고**
        //     AudioRecord(VOICE_RECOGNITION) 로 받아 Deepgram Nova-3 에 한 번 올려 받아 적는다
        //   · 키가 없거나 인터넷이 없거나 HTTP·네트워크 오류면 아래 기존 경로(온디바이스/구글/Whisper)로 넘어간다
        /* v349 🆓 무료 등급은 공용 Deepgram(과금)을 건너뛰고 아래 기기 인식기·Whisper 경로로 듣는다 (무료=0원 원칙 · 유료 등급은 그대로) */
        /* v379 ⑤: BeeChat 음성 타이핑은 0원 기기 인식기 고정 — Deepgram(과금) 경로 금지 */
        if (beechatVoiceBasic) {
            emit("srEngine", "engine" to "device")
            listenWithRecognizer(gen, langTag, continuing, wantInterim)
            return
        }
        if (!freeTierNoDeepgram && !tutorBasicActive && (deepgramFirstOn() || tutorListenActive) && activeDeepgramKey().isNotBlank() && isNetworkAvailable()) {
            startDeepgram(gen, langTag)
            return
        }

        // ==== v199 🔇 무음 직접 마이크(Whisper) 우선 — tests/v199_direct_whisper_mic.py 가 이 순서를 검사한다 ====
        //  준 요청(2026-12-18): "구글 인식기를 쓰면 삼성에서 음량이 내려갔다 올라오고 '띠리띡' 소리가 나요"
        //   · 설정(⚙️ → 🔇 무음 직접 마이크)이 켜져 있고 모델이 준비돼 있으면 구글 SpeechRecognizer 를
        //     **아예 걸지 않고** AudioRecord(VOICE_RECOGNITION) 로 직접 받아 적는다 — OS 음량·비프음이 없다
        //   · 모델이 아직 없으면(첫 실행·업데이트 직후) 받아 두고 이번 한 번만 구글 인식기로 듣는다
        //   · 설정을 끄면 예전처럼 구글 인식기 우선 (정확도 우선 — 삼성 음량 바는 그대로 생길 수 있다)
        if (whisperFirstOn()) {
            if (whisperReady()) {
                startWhisper(gen, langTag)                 // 구글 인식기는 부르지 않는다
                return
            }
            startWhisperPreload()
            Log.w(TAG, "whisper 모델 없음 → 이번 한 번만 SpeechRecognizer (${WhisperEngine.lastError})")
            listenWithRecognizer(gen, langTag, continuing, wantInterim)
            return
        }

        // 1) (설정 꺼짐) 인터넷이 되고 구글 인식기를 쓸 수 있으면 먼저 쓴다 — 한국어·태국어 받아쓰기는
        //    기기 안 whisper 보다 구글 온라인 쪽이 훨씬 정확하다 (v109)
        //    (v111: 이 기기에서 인식기가 계속 실패한 세션이면 처음부터 whisper 로 간다)
        if (!recognizerUnavailable && isNetworkAvailable() && isRecognizerAvailable()) {
            listenWithRecognizer(gen, langTag, continuing, wantInterim)
            return
        }

        // 2) 비행기 모드·인터넷 없음, 또는 이 기기에서 구글 인식기가 안 잡힘 → whisper.cpp
        if (whisperReady()) {
            startWhisper(gen, langTag)
            return
        }

        // 모델을 아직 안 받았으면(첫 실행) 받아 두고, 이번 한 번은 구글 기기 내 인식기로
        startWhisperPreload()
        Log.w(TAG, "whisper 모델 없음 → SpeechRecognizer 로 대체 (${WhisperEngine.lastError})")
        listenWithRecognizer(gen, langTag, continuing, wantInterim)
    }

    /** whisper.cpp 로 한 문장 듣는다 — 말이 끝난 건 소리 크기(VAD)로 스스로 안다. */
    private fun startWhisper(gen: Int, langTag: String) {
        emit("srEngine", "engine" to "whisper")
        val ws = speech ?: WhisperSpeech(this).also { speech = it }
        if (earphoneMode) {
            // v230: 이어폰 모드에서는 Whisper 대기속도도 최소 1,450ms 이상으로
            WhisperSpeech.silenceEndMs = maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong())
                .coerceAtMost(EARPHONE_MAX_SILENCE_MS).toInt()
        }
        ws.start(langTag, object : WhisperSpeech.Callback {
            override fun onResult(text: String) {
                if (gen != srGeneration) return
                // v180: 방금 읽어 준 문장이 스피커에서 되돌아온 것뿐이면 번역하지 않고 버린다
                if (ttsEchoCheck(text)) {
                    Log.i(TAG, "whisper 에코 무시: $text")
                    releaseBluetoothMic()
                    emit("srError", "code" to "no-speech")
                    srFinish()
                    return
                }
                /* v278 🇰🇷 말 끝 억양(피치) — srFinal 직전에 srPitch{dir} 로 넘긴다 */
                try { emit("srPitch", "dir" to ws.lastPitchDir) } catch (t: Throwable) { }
                emit("srFinal", "text" to text)
            }

            override fun onNoSpeech() {
                if (gen != srGeneration) return
                emit("srError", "code" to "no-speech")
            }

            override fun onError(code: String, message: String) {
                if (gen != srGeneration) return
                releaseBluetoothMic()
                emit("srError", "code" to code, "message" to message)
            }

            override fun onEnd() {
                if (gen != srGeneration) return
                // v135: 한 문장 들었으면 바로 이어폰 통화 라우팅을 풀어 음악이 다시 나오게 한다
                //   (자동 대화·AI 음성 대화는 btKeepSession 이라 그대로 유지된다)
                releaseBluetoothMic()
                srFinish()
            }
        })
    }

    /**
     * v201→v204 ⚡ Deepgram Nova-3 로 한 문장 듣는다 — 직접 마이크(AudioRecord) + VAD, 서버는 Nova-3.
     *  · v204: 실시간 WebSocket 스트리밍 — 말하는 동안 중간 결과(srPartial)가 화면에 바로 보이고,
     *    말이 끝나면(speech_final 또는 stop() 의 Finalize→is_final) 최종 발화를 srFinal 로 넘긴다
     *  · 결과가 오면 whisper 와 같이 ttsEchoCheck(6초+낱말 겹침)로 스피커 에코를 버린다
     *  · 말이 없으면 srNoSpeech(+srError no-speech) · srEnd
     *  · HTTP·네트워크·키 오류면 **조용히** 구글 인식기로 넘어간다 — 인식이 멈추지 않게
     */
    private fun startDeepgram(gen: Int, langTag: String) {
        /* v335 🎙 이번 듣기의 실제 엔진을 화면에 알린다 — JS 타이머 OFF 판단(자동모드 Deepgram 연결 시) */
        emit("srEngine", "engine" to "deepgram")
        val key = activeDeepgramKey()
        if (key.isBlank()) {
            // 키가 없으면 Deepgram 을 부르지 않고 기존 경로로 (이론상 startListenNow 에서 걸러진다)
            listenWithRecognizer(gen, langTag, srContinuing, srWantInterim)
            return
        }
        val ds = deepgramSpeech ?: DeepgramSpeech(this).also { deepgramSpeech = it }
        // v226 🎧 이어폰 모드 — 화면이 넘긴 두 언어(sl·tl)를 넘겨 두면 Deepgram 듀얼 스트림으로 정확히 인식한다
        if (earphoneMode) {
            try { ds.setEarphoneLangs(earphoneSl, earphoneTl) } catch (t: Throwable) { }
        }
        /* v326 🎛️ 테스트 튜닝값(증폭·문턱·게이트) — 자동 대화(폰 마이크)에도 적용되므로 이어폰 모드가 아니어도 넘긴다 */
        try { ds.setEarphoneTune(earTuneGain, earTuneGateOn, earTuneFloorDb, earTuneEndpointMs) } catch (t: Throwable) { }
        /* v328: 자동 모드(noSco1) 는 폰 본체 마이크(MIC 소스 + 내장 마이크 선호)로만 녹음 — 시스템이 BT 이어폰 SCO 로 돌리지 않게 */
        try { ds.setNoScoMode(autoStereoNoSco) } catch (t: Throwable) { }
        /* v239 🎧 이어폰 마이크로 듣기 (테스트) 토글도 함께 넘긴다 */
        try { ds.setEarphoneBtMicTest(earphoneBtMicTest) } catch (t: Throwable) { }
        /* v244 🎧 MainActivity.acquireBluetoothMic 이 SCO 라우팅에 성공했는지(WhisperSpeech.bluetoothMic)를 매번 다시 넘긴다 —
           처음 만들어지는 deepgramSpeech 에는 이 flag 가 false 로 남아 communicationDevice 판정이 흔들리는 기기에서 SCO 가 풀렸다 */
        try { ds.setEarphoneBtMic(WhisperSpeech.bluetoothMic) } catch (t: Throwable) { }
        /* v243 📵 이어폰 마이크만 사용 — SCO 3초 무음이어도 폰 마이크로 넘어가지 않는다 */
        try { ds.setEarphoneBtOnly(earphoneBtOnly) } catch (t: Throwable) { }
        /* v248 🔒 켜놓기 전용 대기시간 (테스트) — 켜놓기 세션만 1,500ms 최소값을 건너뛴다 (이어폰·자동 대화는 종전 그대로) */
        val keepTestMs = keepSilenceMs.coerceIn(500, 2500)
        try { ds.setKeepSilence(keepListenActive && !earphoneMode, keepTestMs) } catch (t: Throwable) { }
        // 말이 끝난 걸 빨리 알아채도록 — 화면의 대기속도(0.5·0.7·1·2초)를 그대로 쓴다
        //   (이어폰(통화) 마이크는 말 끝을 잡는 시간이 그대로 체감 지연 — 상한 1.2초 · 최소 0.45초)
        val silenceMs = if (earphoneMode) {
            // v230 🎧 이어폰 모드 — 문장 중간 짧은 쉼표에서 끊기지 않도록 endpointing 최소 1,450ms · 최대 2,500ms
            maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong()).coerceIn(EARPHONE_MIN_SILENCE_MS, EARPHONE_MAX_SILENCE_MS).toInt()
        } else if (tutorListenActive) {
            // v286 ✨ AI 튜터 — 1.3~1.5초 말 끝 대기 (중간 숨쉼에 반쪽 문장을 보내지 않는다)
            tutorSilenceMs.coerceIn(1300, 1500)
        } else if (keepListenActive) {
            // v248 🔒 켜놓기 전용 테스트 대기시간 — DeepgramSpeech.runSession 이 500~2,500ms 그대로 쓴다 (최소 1,500ms 클램프 없음)
            keepTestMs
        } else if (WhisperSpeech.bluetoothMic) {
            whisperSilenceMs.toLong().coerceIn(450L, 1200L).toInt()
        } else {
            whisperSilenceMs.toLong().coerceIn(450L, 2000L).toInt()
        }
        var fellBack = false        // 오류로 구글 인식기로 넘어갔는지 (그때는 srEnd 를 또 보내지 않는다)
        var echoDropped = false     // 읽어 준 목소리가 되돌아와 버렸는지
        var pendingLowWords: List<String> = emptyList()   // v251 ⚠️ onConfidence 가 넘긴 낮은 확신도 단어 — onResult 에서 srConf 로 보낸다
        ds.start(key, langTag, object : DeepgramSpeech.Callback {
            // v336 🎙 Deepgram 서버 VAD(SpeechStarted) — 말 시작 즉시 JS 마지막 활동 갱신(말 도중 대기 모드 방지)
            override fun onSpeechStart() {
                if (gen != srGeneration) return
                emit("speechStart")
            }

            // v204: 실시간 스트리밍 중간 결과(!is_final) → 구글 인식기의 onPartialResults 와 같은 화면 계약(srPartial)
            override fun onPartial(text: String) {
                if (gen != srGeneration) return
                if (text.isBlank()) return
                // v180 규칙 그대로: 읽어 준 문장이 조각조각 되돌아오는 중이면 화면에 넘기지 않는다 (에코가 문장으로 자라는 걸 막는다)
                if (ttsEchoCheck(text)) return
                emit("srPartial", "text" to text)
            }

            // v239 🔄 자동 감도 프리셋 — 워밍업 동안 잰 주변 소음 평균(db)을 화면에 알려 준다 (ambientLevel 이벤트)
            override fun onAmbient(db: Double) {
                if (gen != srGeneration) return
                emit("ambientLevel", "db" to db)
            }

            // v242 🎚️ 지금 마이크 소리(db) 실시간 — 이어폰 설정 시트의 dB 표시 (micLevelDb 이벤트 · 약 10번/초)
            // v244 🎧📱 src = 지금 듣는 마이크 ("sco" 이어폰 마이크 / "phone" 폰 본체 마이크) — dB 줄에 함께 보여 준다
            override fun onLevelDb(db: Double, src: String) {
                if (gen != srGeneration) return
                emit("micLevelDb", "db" to db, "src" to src)
            }

            // v244 🎧📱 세션 시작·SCO 무음 폴백 때 듣는 마이크가 바뀌었다 (micSource 이벤트 — "sco" / "phone")
            override fun onMicSource(src: String) {
                if (gen != srGeneration) return
                emit("micSource", "src" to src)
            }

            // v245 🎧 이어폰 마이크 상태 — "S1" = 📵 이어폰 마이크만 사용 중인데 SCO 라우팅을 열지 못함 (micStatus 이벤트)
            override fun onMicStatus(code: String) {
                if (gen != srGeneration) return
                emit("micStatus", "code" to code)
            }

            // v246 🎧 실제 입력 장치 — AudioRecord.getRoutedDevice() 의 productName · type (micInputDev 이벤트 · 없으면 name="" type=-1)
            override fun onInputDevice(name: String, type: Int) {
                if (gen != srGeneration) return
                emit("micInputDev", "name" to name, "type" to type)
            }

            // v241→v242 🎧 이어폰 마이크(SCO)로 3초 동안 소리가 안 들어오면 — 폰 본체 마이크로 바로 바꾸고 화면에 알린다 (코드 S2)
            //   Deepgram 워커 스레드에서 불리며, releaseBluetoothMic(force=true) 가 통신 장치 해제·MODE_NORMAL 을 먼저 한다
            //   → 그다음 DeepgramSpeech 가 폰 마이크 AudioRecord 를 열어 같은 스트림으로 계속 듣는다
            override fun onScoSilent() {
                if (gen != srGeneration) return
                scoBlockedUntil = SystemClock.uptimeMillis() + SCO_FALLBACK_MS
                Log.w(TAG, "v242 이어폰 마이크(SCO) 무음 감지 → 폰 본체 마이크로 자동 전환 (코드 S2)")
                try { releaseBluetoothMic(force = true) } catch (t: Throwable) { }
                emit("scoFallback", "code" to "S2")
            }

            // v243 📵 이어폰 마이크만 사용 ON — 3초 무음이어도 폰 마이크로 넘어가지 않고 SCO 로 계속 듣는다 (코드 S3)
            override fun onScoSilentBlocked() {
                if (gen != srGeneration) return
                Log.w(TAG, "v243 이어폰 마이크만 사용 — SCO 3초 무음이어도 폰 마이크로 안 넘어감 (코드 S3)")
                emit("scoBlocked", "code" to "S3")
            }

            // v248 🎧 유지하던 이어폰 마이크(SCO) 세션이 4초 동안 0프레임 — 라우팅을 force 로 풀어 다음 턴에 처음부터 다시 연다
            //   (v247 회귀: 턴 사이에 SCO 를 유지한 뒤 「— (소리가 안 들어와요)」에서 영영 안 넘어가던 것)
            //   · scoBlockedUntil 은 세우지 않는다 — 다음 턴 acquireBluetoothMic 이 곧바로 cold start 로 SCO 를 다시 연다
            override fun onScoStale() {
                if (gen != srGeneration) return
                Log.w(TAG, "v248 이어폰 마이크(SCO) 유지 세션 낡음 → 라우팅 해제(force) · 다음 턴에 처음부터 다시 연다")
                try { releaseBluetoothMic(force = true) } catch (t: Throwable) { }
                emit("micSource", "src" to "none")
            }

            // v251 ⚠️ 확신도 낮은 단어 — DeepgramSpeech 가 최종 결과 직전에 넘긴다. 에코로 버리는 문장이면 srConf 도 보내지 않는다
            override fun onConfidence(lowWords: List<String>) {
                if (gen != srGeneration) return
                pendingLowWords = lowWords
            }

            override fun onResult(text: String) {
                if (gen != srGeneration) return
                // v180 규칙 그대로: 방금 읽어 준 문장이 스피커에서 되돌아온 것뿐이면 번역하지 않고 버린다
                if (ttsEchoCheck(text)) {
                    Log.i(TAG, "deepgram 에코 무시: $text")
                    echoDropped = true
                    pendingLowWords = emptyList()
                    releaseBluetoothMic()
                    emit("srError", "code" to "no-speech")
                    srFinish()
                    return
                }
                /* v251 ⚠️ 낮은 확신도 단어가 있으면 srFinal 보다 먼저 srConf 로 넘긴다 (화면: #v251Conf 「⚠️ 틀렸을 수 있어요: …」) */
                val low = pendingLowWords
                pendingLowWords = emptyList()
                if (low.isNotEmpty()) emit("srConf", "words" to org.json.JSONArray(low))
                /* v278 🇰🇷 말 끝 억양(피치) — srFinal 직전에 srPitch{dir} 로 넘긴다 */
                try { emit("srPitch", "dir" to ds.lastPitchDir) } catch (t: Throwable) { }
                /* v326 🔎 끊김 진단 — why(server·local·stop·max·nospeech) · info(한 줄 근거)를 srFinal 과 함께 넘겨 진단 칩 cut= 표시 */
                emit("srFinal", "text" to text, "why" to ds.lastCutWhy, "info" to ds.lastCutInfo)
            }

            override fun onNoSpeech() {
                if (gen != srGeneration) return
                // 페이지는 srNoSpeech 를 모른다 — whisper 와 같은 'no-speech' 오류로도 알려
                // "잘 안 들렸어요" 안내와 자동 대화 재시작이 예전과 똑같이 동작한다
                emit("srNoSpeech", "code" to "no-speech")
                emit("srError", "code" to "no-speech")
            }

            // v318 🎧 10초 무음 자동 대기 — DeepgramSpeech 가 세션 안에서 10초 무음을 감지하면 알린다
            override fun onSilencePause() {
                if (gen != srGeneration) return
                emit("silencePause", "lang" to langTag)
            }

            override fun onError(code: String, message: String) {
                if (gen != srGeneration) return
                if (fellBack) return
                fellBack = true
                /* v244 🎧📱 Deepgram 세션은 끝났다 — 화면의 마이크 표시를 비운다 */
                emit("micSource", "src" to "none")
                /* v245 📵 이어폰 마이크만 사용 — SCO 라우팅 실패(S1)로 폰 마이크를 막은 턴: 구글 인식기(폰 마이크)로 넘어가지 않고
                   이유를 알린 뒤 srEnd 로 끝낸다 — 이어폰 모드 루프가 잠시 뒤 다시 시작해 SCO 부터 다시 연다 */
                if (code == "sco-route") {
                    Log.w(TAG, "v245 이어폰 마이크만 사용 — SCO 라우팅 실패(S1) · 폰 마이크로 안 넘어감 · 잠시 뒤 다시 시도")
                    emit("srError", "code" to "sco-route", "message" to message)
                    srFinish()
                    return
                }
                /* v248 🎧 유지한 SCO 세션이 낡음(4초 0프레임) — 구글 인식기(폰 마이크)로 넘어가지 않고 이번 턴을 끝낸다.
                   라우팅은 이미 onScoStale 에서 force 로 풀었다 — 화면이 곧 다시 듣기를 걸면 acquireBluetoothMic 이 SCO 를 처음부터 새로 연다 */
                if (code == "sco-stale") {
                    Log.w(TAG, "v248 이어폰 마이크(SCO) 세션 낡음 · 이번 턴을 끝내고 다음 턴에 라우팅을 새로 연다")
                    emit("srError", "code" to "sco-stale", "message" to message)
                    srFinish()
                    return
                }
                Log.w(TAG, "Deepgram($code: $message) → 구글 인식기로 이어 듣는다")
                listenWithRecognizer(gen, srLangTag, srContinuing, srWantInterim)
            }

            override fun onEnd() {
                if (fellBack || echoDropped) return     // 그 경로는 각자가 끝냈다
                if (gen != srGeneration) return
                // v244 🎧📱 Deepgram 세션은 끝났다 — 화면의 마이크 표시를 비운다
                emit("micSource", "src" to "none")
                // 한 문장 들었으면 바로 이어폰 통화 라우팅을 풀어 음악이 다시 나오게 한다
                releaseBluetoothMic()
                srFinish()
            }
        }, silenceMs, DeepgramSpeech.DEFAULT_MAX_MS)
    }

    /** 구글 인식기 — 인터넷이 될 때 1순위. 인터넷이 없으면 기기 내 오프라인 팩을 쓴다. */
    private fun listenWithRecognizer(
        gen: Int,
        langTag: String,
        continuing: Boolean,
        wantInterim: Boolean
    ) {
        if (!isRecognizerAvailable()) {
            // v111: 마이크 권한은 있는데 구글 인식기 서비스가 없으면 '권한 허용'이 아니다 —
            //       페이지가 자동 대화를 꺼 버리지 않도록 whisper 로 이어서 듣는다
            if (hasMic() && whisperReady()) {
                recognizerUnavailable = true
                fallbackToWhisper("no_recognizer")
                return
            }
            emit("srError", "code" to "service-not-allowed", "message" to "no_recognizer")
            srFinish()
            return
        }

        emit("srEngine", "engine" to "google")
        val existing = recognizer
        srContinuing = continuing
        srWantInterim = wantInterim
        // (v143: 이어폰은 beginListen 에서 SCO 링크가 열린 뒤에 이 함수가 불린다 — 여기서 또 기다리지 않는다)
        val tag = if (langTag.isBlank()) "ko-KR" else langTag
        // v200: Android 12+ · 설정 켜짐 · 이 언어가 아직 온디바이스에서 실패하지 않았으면 온디바이스 인식기로
        val useOnDevice = canUseOnDeviceRecognizer(tag)
        // 말이 끝난 걸 빨리 알아채도록 — 페이지의 대기속도(0.5·0.7·1·2초)를 그대로 쓴다
        // v146: 이어폰(통화) 마이크는 말 끝을 잡는 시간이 그대로 체감 지연이 된다 — 상한을 1.2초로 줄인다
        //   (수동·자동 모드에서 말이 끝난 뒤 결과가 나오기까지 길게 기다리던 원인)
        val silenceMs = if (earphoneMode) {
            // v230 🎧 이어폰 모드 — 대기속도 최소 1,450ms (문장 중간 쉼에서 끊기지 않게)
            maxOf(EARPHONE_MIN_SILENCE_MS, whisperSilenceMs.toLong()).coerceIn(EARPHONE_MIN_SILENCE_MS, EARPHONE_MAX_SILENCE_MS)
        } else if (WhisperSpeech.bluetoothMic) {
            whisperSilenceMs.toLong().coerceIn(450L, 1200L)
        } else {
            whisperSilenceMs.toLong().coerceIn(450L, 2000L)
        }
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, tag)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, tag)
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, wantInterim || continuing)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, packageName)
            putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, silenceMs)
            putExtra(
                RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, silenceMs
            )
            // v146: 600ms 였다 — 블루투스 이어폰으로 짧게 말한 단어("네"·"얼마"·"가자")가
            //   이 길이에 못 미쳐 통째로 무시됐다. 200ms 로 낮춰 짧은 말도 인식되게 한다.
            putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS, 200L)
            // 인터넷이 없으면 핸드폰에 받아 둔 오프라인 음성인식 팩을 쓴다
            // (v200: 온디바이스 인식기를 쓸 때는 EXTRA_PREFER_OFFLINE 을 붙이지 않는다)
            if (!isNetworkAvailable() && !useOnDevice) {
                putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
            }
        }

        // v143: 이어폰(통화) 마이크로 듣는 중에는 쓰던 인식기를 cancel() 로 급히 재사용하지 않는다.
        //   SCO 세션 위에서 재사용하면 인식기 내부 오디오 세션이 꼬여
        //   ERROR_AUDIO · ERROR_RECOGNIZER_BUSY · no-speech 가 끝없이 반복된다
        //   (자동 모드에서 '음성 인식이 안 돼' 의 원인) — 깨끗이 버리고 220ms 뒤 새로 만들어 건다.
        // v200: 온디바이스 ↔ 표준 인식기가 바뀌어야 하면(설정 전환·온디바이스 폴백) 깨끗이 버리고 새로 만든다
        if (existing != null && (WhisperSpeech.bluetoothMic || recognizerOnDevice != useOnDevice)) {
            recognizer = null
            try {
                existing.setRecognitionListener(null)
            } catch (e: Exception) {
                // 무시
            }
            try {
                existing.destroy()
            } catch (e: Exception) {
                // 무시
            }
            ui.postDelayed({
                if (gen != srGeneration) return@postDelayed
                startNewRecognizer(gen, intent, tag)
            }, BT_SETTLE_MS)
            return
        }

        if (existing == null) {
            // 방금 만드는 인식기 — 여기에 cancel() 을 걸면 MIUI/HyperOS 에서 ERROR_CLIENT 가 난다
            startNewRecognizer(gen, intent, tag)
            return
        }

        // 폰·유선 마이크: 쓰던 인식기를 그대로 다시 건다
        val r = existing
        recognizer = r
        r.setRecognitionListener(listenerFor(gen))
        try {
            r.cancel()
        } catch (e: Exception) {
            // 무시
        }
        ui.postDelayed({
            if (gen != srGeneration) return@postDelayed
            try {
                quietRecognizerBeep()               // v177: 자동 대화 모드의 '띠' 소리 억제
                r.startListening(intent)
            } catch (e: Exception) {
                emit("srError", "code" to "other", "message" to (e.message ?: "start_failed"))
            }
        }, SR_REUSE_MS)
    }

    /**
     * v143: 새 SpeechRecognizer 를 만들어 곷바로 건다.
     *  · 블루투스(통화) 중이면 listenWithRecognizer 가 쓰던 인식기를 destroy 한 뒤 220ms 뒤에 부른다
     *  · 그 외(처음 만들 때)는 그대로 부른다
     */
    private fun startNewRecognizer(gen: Int, intent: Intent, langTag: String) {
        if (gen != srGeneration) return
        val made = createRecognizer(langTag)
        if (made == null) {
            if (hasMic() && whisperReady()) {
                recognizerUnavailable = true
                fallbackToWhisper("create_failed")
                return
            }
            emit("srError", "code" to "service-not-allowed", "message" to "no_recognizer")
            srFinish()
            return
        }
        recognizer = made
        made.setRecognitionListener(listenerFor(gen))
        try {
            quietRecognizerBeep()                   // v177: 자동 대화 모드의 '띠' 소리 억제
            made.startListening(intent)
        } catch (e: Exception) {
            emit("srError", "code" to "other", "message" to (e.message ?: "start_failed"))
        }
    }

    /**
     * v200: 인식기 만들기 — Android 12(API 31)+ 에서 설정이 켜져 있고 온디바이스 인식기를 쓸 수 있으면
     *   SpeechRecognizer.createOnDeviceSpeechRecognizer(this) 로 먼저 만든다.
     *   생성이 실패하면 이번 세션·이 언어는 표준 인식기(createSpeechRecognizer)로 넘어간다.
     */
    private fun createRecognizer(langTag: String): SpeechRecognizer? {
        if (canUseOnDeviceRecognizer(langTag)) {
            try {
                val onDev = SpeechRecognizer.createOnDeviceSpeechRecognizer(this)
                if (onDev != null) {
                    recognizerOnDevice = true
                    Log.i(TAG, "온디바이스 SpeechRecognizer 로 듣는다 ($langTag)")
                    return onDev
                }
            } catch (e: Exception) {
                Log.w(TAG, "온디바이스 인식기 생성 실패 → 표준 인식기로: ${e.message}")
            }
            onDeviceSrFailedLangs.add(langTag)
        }
        return try {
            recognizerOnDevice = false
            SpeechRecognizer.createSpeechRecognizer(this)
        } catch (e: Exception) {
            Log.w(TAG, "SpeechRecognizer 생성 실패: ${e.message}")
            null
        }
    }

    /**
     * v200: 온디바이스 SpeechRecognizer 를 쓸 수 있는지
     *   · Android 12(API 31) 이상
     *   · ⚙️ 설정(기기 내 음성인식 우선) 이 켜져 있음 (기본 켜짐)
     *   · 이번 세션에서 이 언어가 온디바이스 실패로 표준 인식기로 넘어가지 않았음
     *   · SpeechRecognizer.isOnDeviceRecognitionAvailable(this) == true
     */
    private fun canUseOnDeviceRecognizer(langTag: String): Boolean {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) return false
        if (!onDeviceSpeechOn()) return false
        if (onDeviceSrFailedLangs.contains(langTag)) return false
        return try {
            SpeechRecognizer.isOnDeviceRecognitionAvailable(this)
        } catch (e: Exception) {
            Log.w(TAG, "온디바이스 인식기 확인 실패: ${e.message}")
            false
        }
    }

    /** v200: 온디바이스 인식기 첫 시도에서 표준 인식기로 자동 전환할 오류들 */
    private fun isOnDeviceFallbackError(error: Int): Boolean = when (error) {
        SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED,
        SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE,
        SpeechRecognizer.ERROR_RECOGNIZER_BUSY,
        SpeechRecognizer.ERROR_CLIENT -> true
        else -> false
    }

    /** v200: 📱 온디바이스(기기 안) SpeechRecognizer 우선 설정 — jb_ai_prefs, 기본은 켜짐 */
    private fun onDeviceSpeechOn(): Boolean = try {
        aiPrefs.getBoolean(KEY_ON_DEVICE_SR, true)
    } catch (e: Exception) {
        true
    }

    /** 이 기기에 구글 음성인식 서비스가 있는지 (없으면 service-not-allowed) */
    private fun isRecognizerAvailable(): Boolean = try {
        SpeechRecognizer.isRecognitionAvailable(this)
    } catch (e: Exception) {
        Log.w(TAG, "SpeechRecognizer 확인 실패: ${e.message}")
        false
    }

    /**
     * v201: ⚡ 무음 고성능 마이크(Deepgram) 우선 설정 — jb_ai_prefs, 기본 켜짐.
     *   껐다 켠 적이 없으면 켜짐이다 (설정을 건드리지 않은 사용자는 앱을 열자마자 Deepgram 으로 듣는다).
     */
    private fun deepgramFirstOn(): Boolean = try {
        // v206: ⚙️ 설정에서 마이크 토글 3개를 UI에서 없앴다 — Deepgram 무음 고성능 마이크는 항상 기본 활성화.
        //       (예전에 꺼 둔 값이 남아 있어도 항상 켜짐으로 본다 · 키가 없거나 오프라인이면 기존 폴백이 자동으로 처리)
        true
    } catch (e: Exception) {
        true
    }

    /**
     * v201: 지금 쓸 Deepgram 키 — 사용자가 ⚙️ 에서 넣은 키가 있으면 그것, 없으면 빌드에 넣은 키.
     *   키 값은 로그·화면에 절대 남기지 않는다 (길이만 남긴다).
     */
    private fun activeDeepgramKey(): String {
        val saved = try {
            aiPrefs.getString(KEY_DEEPGRAM_KEY, "") ?: ""
        } catch (e: Exception) {
            ""
        }
        if (saved.isNotBlank()) return saved.trim()
        val built = try {
            BuildConfig.DEEPGRAM_API_KEY
        } catch (e: Exception) {
            ""
        }
        return built.trim()
    }

    /** whisper.cpp 로 지금 바로 들을 수 있는지 (모델 + 네이티브 라이브러리) */
    private fun whisperReady(): Boolean = WhisperEngine.hasModel(this) && WhisperEngine.available(this)

    /**
     * v200: 🔇 무음 직접 마이크(Whisper) 우선 설정 — jb_ai_prefs 의 값, 기본은 꺼짐.
     *   켜져 있으면 startListenNow 가 SpeechRecognizer 를 거치지 않고 바로 startWhisper 로 간다.
     *   (삼성 OneUI 에서 인식기가 만드는 통화 음량 막대·'띠리띡' 비프음이 없어진다)
     *   v199 에서는 기본 켜짐이었으나 v200 에서 온디바이스 인식기를 시험하기 위해 기본 꺼짐으로 되돌렸다.
     */
    private fun whisperFirstOn(): Boolean = try {
        aiPrefs.getBoolean(KEY_WHISPER_FIRST, false)
    } catch (e: Exception) {
        false
    }

    /**
     * v199: 직접 마이크(Whisper) 모델을 미리 받아 둔다 — 이미 받는 중이면 겹쳐 받지 않는다(AtomicBoolean).
     *   모델이 오기 전까지는 이번 한 번만 구글 인식기로 듣고, 다음 듣기부터는 직접 마이크로 간다.
     */
    private fun startWhisperPreload() {
        if (!whisperPreloading.compareAndSet(false, true)) return
        if (!whisperPreloadToastShown) {
            whisperPreloadToastShown = true
            ui.post {
                try {
                    Toast.makeText(this, "📥 무음 직접 마이크 모델 준비 중…", Toast.LENGTH_SHORT).show()
                } catch (e: Exception) {
                    // 무시 — 알림을 못 띄워도 다운로드는 계속한다
                }
            }
        }
        Thread({
            try {
                WhisperEngine.preload(applicationContext)
            } catch (t: Throwable) {
                Log.w(TAG, "whisper 모델 준비 실패: ${t.message}")
            } finally {
                whisperPreloading.set(false)
            }
        }, "whisper-model").start()
    }

    /**
     * 구글 인식기를 포기하고 이번 턴부터 whisper 로 듣는다 (v111).
     * 페이지는 beginListen 에서 이미 srStart 를 받아 '듣는 중' 이므로 여기서 또 보내지 않는다.
     */
    private fun fallbackToWhisper(reason: String) {
        Log.w(TAG, "구글 인식기($reason) → whisper 로 이어서 듣는다")
        destroyRecognizer()
        srGeneration++
        val g = srGeneration
        ui.postDelayed({ if (g == srGeneration) startWhisper(g, srLangTag) }, 120)
    }

    /** 구글 인식기를 다시 걸어도 소용없는 오류 — whisper 로 넘어갈 신호 */
    private fun isFatalRecognizerError(error: Int): Boolean = when (error) {
        SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS,
        SpeechRecognizer.ERROR_SERVER,
        SpeechRecognizer.ERROR_NETWORK,
        SpeechRecognizer.ERROR_NETWORK_TIMEOUT,
        SpeechRecognizer.ERROR_CLIENT -> true
        else -> false
    }

    private fun listenerFor(gen: Int): RecognitionListener = object : RecognitionListener {
        override fun onReadyForSpeech(params: Bundle?) {
            // 시작 알림은 beginListen 에서 이미 보냈다
        }

        override fun onBeginningOfSpeech() {}

        override fun onRmsChanged(rmsdB: Float) {}

        override fun onBufferReceived(buffer: ByteArray?) {}

        override fun onEndOfSpeech() {}

        override fun onError(error: Int) {
            if (gen != srGeneration) return
            // v200: 온디바이스 인식기가 이 언어를 지원하지 않거나 첫 시도에서 실패하면
            //   같은 세션·같은 언어는 표준(구글) 인식기로 자동 전환한다 — 인식이 멈추지 않게.
            if (recognizerOnDevice && isOnDeviceFallbackError(error) &&
                !onDeviceSrFailedLangs.contains(srLangTag)
            ) {
                onDeviceSrFailedLangs.add(srLangTag)
                Log.w(TAG, "온디바이스 인식기 오류($error) → 표준 인식기로 자동 전환 (${srLangTag})")
                val cont = srContinuing
                val interim = srWantInterim
                destroyRecognizer()
                srGeneration++
                val g = srGeneration
                ui.postDelayed({
                    if (g == srGeneration) listenWithRecognizer(g, srLangTag, cont, interim)
                }, 120)
                return
            }
            // v143: 자동 모드에서 오디오 세션이 꼬였을 때(ERROR_AUDIO · ERROR_RECOGNIZER_BUSY)는
            //   반쫀 인식기를 걷어내 둔다 — 다음 턴은 깨끗한 새 인스턴스로 시작되어 스스로 복구된다.
            if (error == SpeechRecognizer.ERROR_AUDIO || error == SpeechRecognizer.ERROR_RECOGNIZER_BUSY) {
                val dead = recognizer
                recognizer = null
                try {
                    dead?.setRecognitionListener(null)
                } catch (e: Exception) {
                    // 무시
                }
                try {
                    dead?.destroy()
                } catch (e: Exception) {
                    // 무시
                }
                Log.w(TAG, "인식기 오디오 오류($error) → 인식기를 버리고 다음 턴에 새로 만든다")
            }
            // v146: 오디오 세션이 깨진 경우(ERROR_AUDIO)는 구글 인식기를 다시 걸어도 같은 오류가 반복된다 —
            //   수동 모드에서도 기기 안 Whisper 로 바로 넘겨 이번 턴의 말을 놓치지 않게 한다
            if (error == SpeechRecognizer.ERROR_AUDIO && hasMic() && whisperReady()) {
                fallbackToWhisper("bt_audio")
                return
            }
            // 이어 듣기 중 "말이 없었음"은 오류가 아니라 다음 차례다.
            // whisper 로 넘어가지 않고 구글 인식기를 조용히 다시 건다 (느린 whisper 에 갇히지 않게).
            if (srContinuing &&
                (error == SpeechRecognizer.ERROR_NO_MATCH || error == SpeechRecognizer.ERROR_SPEECH_TIMEOUT)
            ) {
                ui.postDelayed({
                    if (gen == srGeneration) listenWithRecognizer(gen, srLangTag, true, srWantInterim)
                }, 200)
                return
            }
            // v111: 마이크 권한은 있는데 구글 인식기가 실패하는 경우(서비스 없음·권한 오류·
            // 서버/네트워크 오류·MIUI ERROR_CLIENT)에는 '권한을 허용해 주세요'로 자동 대화를
            // 꺼 버리지 않고 whisper 로 이어서 듣는다. 두 번 실패하면 이번 세션은 whisper 만 쓴다.
            if (hasMic() && whisperReady() && isFatalRecognizerError(error)) {
                recognizerFails++
                if (recognizerFails >= 2) recognizerUnavailable = true
                fallbackToWhisper(if (!isNetworkAvailable()) "offline" else "error_$error")
                return
            }
            val code = when (error) {
                SpeechRecognizer.ERROR_NO_MATCH,
                SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> "no-speech"

                SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "not-allowed"
                SpeechRecognizer.ERROR_CLIENT,
                SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> "aborted"

                SpeechRecognizer.ERROR_NETWORK,
                SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "network"

                SpeechRecognizer.ERROR_AUDIO -> "audio-capture"
                // 서버 오류를 service-not-allowed 로 보내면 페이지가 "마이크 권한을 허용해 주세요" 로
                // 잘못 알리고 자동 대화를 꺼 버린다 — 네트워크 오류로 알린다
                SpeechRecognizer.ERROR_SERVER -> "network"
                else -> "other"
            }
            emit("srError", "code" to code, "raw" to error)
            // v135: 이번 듣기가 끝났으면 이어폰 통화 라우팅을 풀어 음악이 다시 나오게 한다
            releaseBluetoothMic()
            srActive = false
            emit("srEnd")
        }

        override fun onResults(results: Bundle?) {
            if (gen != srGeneration) return
            recognizerFails = 0                 // 인식기가 살아 있다 — whisper 로 넘어가지 않는다
            val text = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                ?.firstOrNull() ?: ""
            // v180: 방금 읽어 준 문장("집에 가고 싶어요")이 마이크로 되돌아온 것이면 번역하지 않는다
            if (text.isNotEmpty() && ttsEchoCheck(text)) {
                Log.i(TAG, "인식기 에코 무시: $text")
                releaseBluetoothMic()
                emit("srError", "code" to "no-speech")
                srFinish()
                return
            }
            if (text.isNotEmpty()) {
                emit("srFinal", "text" to text)
            } else {
                emit("srError", "code" to "no-speech")
            }
            // v135: 한 문장 받아 적었으면 이어폰 통화 라우팅을 푼다 (음악 재생 재개)
            releaseBluetoothMic()
            srFinish()
        }

        override fun onPartialResults(partialResults: Bundle?) {
            if (gen != srGeneration) return
            val text = partialResults?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                ?.firstOrNull() ?: ""
            if (text.isNotEmpty()) {
                recognizerFails = 0
                // v180: 읽어 준 문장이 조각조각 되돌아오는 중이면 화면에 넘기지 않는다 (에코가 문장으로 자라는 걸 막는다)
                if (ttsEchoCheck(text)) return
                emit("srPartial", "text" to text)
            }
        }

        override fun onEvent(eventType: Int, params: Bundle?) {}
    }

    /**
     * v177: 듣기 세션이 끝났다 — 표시를 내리고 화면에 srEnd 를 알린다.
     *  · 읽기(에코) 때문에 우리가 먼저 닫을 때도 이 자리를 지난다 (화면의 '듣는 중' 이 바로 내려간다)
     */
    private fun srFinish() {
        srActive = false
        emit("srEnd")
        // v230: 이어폰 모드에서 듣기·읽기가 끝나면 1.5초 뒤 워치독 — 화면이 꺼져 JS 가 다음 듣기를 못 걸면 깨운다
        scheduleEarphoneWatchdog("srFinish")
    }

    /* ==== v230 🎧 이어폰 모드 화면 꺼짐 워치독 ================================================
       화면이 꺼지면 WebView 가 JS 타이머를 스로틀 해 v221EarLoop 가 다음 듣기 턴으로 못 넘어간다.
       DeepgramSpeech onEnd / TTS onDone 뒤 1.5초 안에 JS 가 새 startListening 을 부르지 않았으면
       Kotlin Handler 가 window.jb230EarKick() 을 직접 불러 다음 듣기를 이어 간다. */
    private fun cancelEarphoneWatchdog() {
        earWatchdogSeq.incrementAndGet()
    }

    private fun scheduleEarphoneWatchdog(reason: String) {
        if (!earphoneMode || earphonePausedByCall) return      // v237 📞 통화 중에는 재시도하지 않는다
        val token = earWatchdogSeq.incrementAndGet()
        ui.postDelayed({
            if (!earphoneMode || token != earWatchdogSeq.get()) return@postDelayed
            if (earphonePausedByCall) return@postDelayed       // v237 📞 통화 중이면 깨우지 않는다
            if (srActive) return@postDelayed
            try {
                webView.evaluateJavascript("window.jb230EarKick && window.jb230EarKick()", null)
                Log.i(TAG, "v230 화면 꺼짐 워치독 → JS 듣기 루프 깨우기 ($reason)")
            } catch (t: Throwable) {
                Log.w(TAG, "v230 워치독 호출 실패: ${t.message}")
            }
        }, EARPHONE_WATCHDOG_MS)
    }

    /* ==== v237 📞 전화 통화 시 이어폰 모드 자동 일시정지 → 통화 종료 후 자동 재개 ==========================
       · READ_PHONE_STATE 권한을 새로 요구하지 않는다 — AudioManager.getMode() 를 500ms 마다 확인하고
         (이미 권한이 있으면 TelephonyManager.callState 도 참고) AudioFocus LOSS_TRANSIENT/LOSS 도 함께 본다
       · 통화 중이면 earphonePausedByCall=true → DeepgramSpeech.cancel() · TTS/스테레오 중지 · 워치독 재시도 금지
       · MODE_NORMAL 로 돌아온 뒤 약 600ms 안정화하면(earphoneMode 가 여전히 켜져 있으면) 자동으로 듣기를 재개한다 */
    private fun startEarphoneCallWatch() {
        earCallWatchOn = true
        earCallStableSince = 0L
        try { ui.removeCallbacks(earCallWatchRunnable) } catch (t: Throwable) { }
        ui.post(earCallWatchRunnable)
    }

    private fun stopEarphoneCallWatch() {
        earCallWatchOn = false
        earCallStableSince = 0L
        try { ui.removeCallbacks(earCallWatchRunnable) } catch (t: Throwable) { }
    }

    /* ==== v243 📴 화면 꺼짐 이어폰 펄스 — setEarphoneMode(on) 에서 켜고 끈다 ==========================
       · evaluateJavascript 는 JS 타이머가 얼어 있어도 실행되므로 1.5초마다 v243EarPulse 로 파이프라인을 민다
       · 통화 일시정지(earphonePausedByCall) 중에는 부르지 않는다 (v237 통화 감시가 재개를 맡는다) */
    private fun startEarphonePulse() {
        earPulseOn = true
        try { ui.removeCallbacks(earPulseRunnable) } catch (t: Throwable) { }
        ui.postDelayed(earPulseRunnable, EARPHONE_PULSE_MS)
    }

    private fun stopEarphonePulse() {
        earPulseOn = false
        try { ui.removeCallbacks(earPulseRunnable) } catch (t: Throwable) { }
    }

    /** v237 📞 지금 통화 중(벨 울림 · 일반 통화 · 인터넷 통화)인지 — 권한 없이 되는 AudioManager.getMode() 로 먼저 판단 */
    @SuppressLint("MissingPermission")
    private fun isCallActiveNow(): Boolean {
        try {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            val mode = try { am?.mode ?: AudioManager.MODE_NORMAL } catch (t: Throwable) { AudioManager.MODE_NORMAL }
            /* v241 🐛 이어폰 마이크로 듣기(테스트)를 켜면 acquireBluetoothMic 이 SCO 링크를 열려고 직접 MODE_IN_COMMUNICATION 을 건다.
               v237 통화 감시가 그걸 통화로 오인해 500ms 만에 pauseEarphoneForCall → 듣기가 영영 멈추던 버그
               → 우리가 건 통신 모드(btSessionActive + 통신 장치가 이어폰)은 통화가 아니다 */
            val ownSco = btSessionActive && am != null && isBluetoothCommOpen(am)
            /* v247 🎧 통신 장치가 null 로 읽히는 기기에서도, 우리가 유지 중인 SCO(btSessionActive + bluetoothMic)는 통화가 아니다 */
            val ownScoKept = ownSco || (btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep())
            /* v250 🎧 블루투스가 꺼졌는데 우리 SCO 표시(btSessionActive)가 남아 있으면 그 통신 모드는 통화가 아니라 우리 잔재다
               — 예전에는 earScoKeep()(블루투스 켜짐 조건)이 false 가 되어 통화로 오인 → pauseEarphoneForCall 로 이어폰 모드가 멈췄다 */
            val ownStaleNoBt = btSessionActive && !bluetoothEnabled()
            if (mode == AudioManager.MODE_IN_CALL || mode == AudioManager.MODE_RINGTONE) return true
            if (mode == AudioManager.MODE_IN_COMMUNICATION && !ownScoKept && !ownStaleNoBt) return true
        } catch (t: Throwable) { }
        // READ_PHONE_STATE 가 이미 허용된 기기에서만 TelephonyManager.callState 도 참고한다 (새로 요구하지 않는다)
        try {
            if (checkSelfPermission(Manifest.permission.READ_PHONE_STATE) == PackageManager.PERMISSION_GRANTED) {
                val tm = getSystemService(Context.TELEPHONY_SERVICE) as? TelephonyManager
                @Suppress("DEPRECATION")
                val st = tm?.callState ?: TelephonyManager.CALL_STATE_IDLE
                if (st == TelephonyManager.CALL_STATE_RINGING || st == TelephonyManager.CALL_STATE_OFFHOOK) return true
            }
        } catch (t: Throwable) { }
        return false
    }

    /** v237 📞 통화 감지 → 이어폰 모드 듣기(Deepgram)·TTS 를 깔끔하게 일시정지한다 (워치독도 재시도하지 않는다) */
    private fun pauseEarphoneForCall(reason: String) {
        if (!earphoneMode || earphonePausedByCall) return
        earphonePausedByCall = true
        earCallStableSince = 0L
        try { cancelEarphoneWatchdog() } catch (t: Throwable) { }
        ui.post {
            try { stopEarCue() } catch (t: Throwable) { }
            try { speakStopSeq.incrementAndGet() } catch (t: Throwable) { }
            try { tts?.stop() } catch (t: Throwable) { }
            try { stopStereoPlayback() } catch (t: Throwable) { }
            ttsBusy = false
            ttsEndedAt = SystemClock.uptimeMillis()
            try { deepgramSpeech?.setTtsSuppress(false, 0L) } catch (t: Throwable) { }
            srGeneration++
            listenReqSeq++
            srActive = false
            try { deepgramSpeech?.cancel() } catch (t: Throwable) { }
            try { speech?.cancel() } catch (t: Throwable) { }
            destroyRecognizer()
            /* v247 🎧 통화 중에는 유지하던 이어폰 마이크(SCO) 세션도 반드시 푼다 — 통화가 끝나면 다음 턴에 다시 연다 */
            try { releaseBluetoothMic(force = true) } catch (t: Throwable) { }
            try { webView.evaluateJavascript("window.jb237EarCallPause && window.jb237EarCallPause()", null) } catch (t: Throwable) { }
            emit("srEnd")
            Log.i(TAG, "v237 📞 통화 감지 → 이어폰 모드 일시정지 ($reason)")
        }
    }

    /** v237 📞 통화 종료(약 600ms 안정화) → 이어폰 모드가 켜져 있으면 자동으로 듣기 재개 */
    private fun resumeEarphoneAfterCall(reason: String) {
        if (!earphoneMode || !earphonePausedByCall) return
        earphonePausedByCall = false
        earCallStableSince = 0L
        Log.i(TAG, "v237 📞 통화 종료 → 이어폰 모드 자동 재개 ($reason)")
        ui.post {
            try { webView.evaluateJavascript("window.jb237EarCallResume && window.jb237EarCallResume()", null) } catch (t: Throwable) { }
            scheduleEarphoneWatchdog("callResumed")   // 1.5초 안에 JS 가 듣기를 못 걸면 Kotlin 워치독이 깨운다
        }
    }

    /**
     * v177: 읽기 시작 — 읽는 동안에는 마이크를 열어 두지 않는다 (스피커 소리를 다시 먹지 않게).
     *  · 읽고 있던 중이면 듣던 인식기를 그 자리에서 닫고 화면에 srEnd 로 알린다
     *  · 화면은 읽기가 끝난 뒤(잔향 시간이 지난 뒤) 다시 듣기를 건다
     */
    private fun startTtsSession() {
        ttsBusy = true
        try { deepgramSpeech?.setTtsSuppress(true) } catch (e: Exception) { }   // v332 TTS 재생 중 전송 억제
        if (!srActive) return
        srGeneration++          // 늦게 도착하는 인식 결과는 모두 버린다
        listenReqSeq++          // 읽기 때문에 미뤄 둔 듣기 요청도 버린다
        try {
            speech?.cancel()
        } catch (e: Exception) {
            // 무시
        }
        // v201: 읽기를 시작하면 Deepgram 듣던 것도 그 자리에서 버린다 (스피커 소리를 다시 먹지 않게)
        try {
            deepgramSpeech?.cancel()
        } catch (e: Exception) {
            // 무시
        }
        destroyRecognizer()
        releaseBluetoothMic()
        srFinish()
    }

    /** v177: 읽기 끝(정상·오류·멈추기) — 여기서부터 TTS_MIC_GAP_MS(1.5초, v198) 만큼 쉬었다가 마이크를 연다 */
    private fun endTtsSession() {
        ttsBusy = false
        ttsEndedAt = SystemClock.uptimeMillis()
        ttsEchoAt = ttsEndedAt          // v180: 이 순간부터(6초, v198) 방금 읽은 문장을 에코로 본다
        try { deepgramSpeech?.setTtsSuppress(false, EARPHONE_TTS_ECHO_TAIL_MS) } catch (e: Exception) { }   // v332 재생 직후 최소 에코 꼬리 가드
    }

    /** v198: 낱말 조각 — 소문자 글자·숫자 덩어리로 나눈다 (공백·문장부호는 구분자) */
    private fun ttsEchoTokens(s: String?): List<String> {
        val t = (s ?: "").lowercase()
        val out = ArrayList<String>()
        val b = StringBuilder()
        for (c in t) {
            if (c.isLetterOrDigit()) b.append(c)
            else if (b.isNotEmpty()) { out.add(b.toString()); b.setLength(0) }
        }
        if (b.isNotEmpty()) out.add(b.toString())
        return out
    }

    /**
     * v198: 낱말 겹침 비율(0~1) — 긴 쪽 낱말 수로 나눈다.
     *   "write or speak here" ↔ "right or speak here" → 3/4 = 0.75 (발음만 비슷하게 잘못 들린 스피커 에코)
     */
    private fun ttsEchoWordOverlap(a: List<String>, b: List<String>): Double {
        if (a.isEmpty() || b.isEmpty()) return 0.0
        val counts = HashMap<String, Int>()
        for (w in a) counts[w] = (counts[w] ?: 0) + 1
        var common = 0
        for (w in b) {
            val n = counts[w] ?: 0
            if (n > 0) { common++; counts[w] = n - 1 }
        }
        return common.toDouble() / maxOf(a.size, b.size).toDouble()
    }

    /** v198: 앞머리가 70% 이상 같은가 (잘린 에코·앞이 살짝 붙은 에코) — 짧은 쪽이 4글자 이상일 때 */
    private fun ttsEchoPrefixSame(a: String, b: String): Boolean {
        val n = minOf(a.length, b.length)
        if (n < TTS_ECHO_MIN_LEN) return false
        var i = 0
        while (i < n && a[i] == b[i]) i++
        return i.toDouble() / n.toDouble() >= 0.7
    }

    /** v180: 에코 판별용 정규화 — 공백·문장부호·기호를 지우고 소문자로 */
    private fun ttsEchoNorm(s: String?): String {
        val t = (s ?: "").lowercase()
        val b = StringBuilder(t.length)
        for (c in t) {
            if (c.isLetterOrDigit()) b.append(c)
        }
        return b.toString()
    }

    /** v180: 글자 하나씩 다른 정도(0~1). 1 = 완전히 같다 */
    private fun ttsEchoSim(a: String, b: String): Double {
        if (a.isEmpty() && b.isEmpty()) return 1.0
        if (a.isEmpty() || b.isEmpty()) return 0.0
        if (a == b) return 1.0
        val n = a.length
        val m = b.length
        if (n == 0 || m == 0) return 0.0
        var prev = IntArray(m + 1) { it }
        var cur = IntArray(m + 1)
        for (i in 1..n) {
            cur[0] = i
            val ca = a[i - 1]
            for (j in 1..m) {
                val cost = if (ca == b[j - 1]) 0 else 1
                cur[j] = minOf(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            }
            val t = prev; prev = cur; cur = t
        }
        val d = prev[m]
        return 1.0 - d.toDouble() / maxOf(n, m).toDouble()
    }

    /**
     * v180: 방금 TTS로 읽어 준 문장이 마이크로 되돌아온 것인가.
     *  · v198: 읽기가 끝난 뒤 6초 안 — 같거나, 한쪽이 다른 쪽을 품거나 앞머리가 같거나,
     *    낱말이 50% 이상 겹치거나(발음 비슷한 잘못 들림 포함), 70% 이상 닮으면 에코
     *  · 그 뒤 8초까지는 더 보수적으로(같거나 85% 이상) 에코로 본다
     *  · 4글자보다 짧은 말("네"·"예")은 사용자의 대답일 수 있으므로 에코로 버리지 않는다
     */
    private fun ttsEchoCheck(text: String?): Boolean {
        val raw = ttsEchoNorm(text)
        if (raw.length < TTS_ECHO_MIN_LEN) return false
        val said = ttsEchoText
        if (said.isEmpty()) return false
        val at = ttsEchoAt
        if (at <= 0L) return false
        val gap = SystemClock.uptimeMillis() - at
        if (gap < 0L || gap > TTS_ECHO_GAP_MS) return false
        val tight = gap <= TTS_ECHO_WINDOW_MS
        if (raw == said) return true
        // 한쪽이 다른 쪽을 통째로 품고 있거나 앞머리가 같으면 같은 소리다
        //   ("집에가고싶어요" ⊂ "집에가고싶어요정말", 앞·뒤가 잘려 돌아온 에코)
        if (raw.length >= TTS_ECHO_MIN_LEN && said.length >= TTS_ECHO_MIN_LEN) {
            val short = minOf(raw.length, said.length)
            val long = maxOf(raw.length, said.length)
            if (short.toDouble() / long.toDouble() >= 0.5 &&
                (raw.contains(said) || said.contains(raw) || ttsEchoPrefixSame(raw, said))
            ) return true
        }
        // v198: 낱말 겹침 50% 이상 — "Write or speak here" 가 "right or speak here" 로 잘못 들려도
        //   6초 안이면 에코로 버린다 (발음만 비슷한 낱말도 같은 소리로 본다)
        if (tight) {
            val wa = ttsEchoTokens(text)
            val wb = ttsEchoTokens(ttsEchoText)
            if (wa.isNotEmpty() && wb.isNotEmpty() &&
                ttsEchoWordOverlap(wa, wb) >= TTS_ECHO_WORD_OVERLAP
            ) return true
        }
        val sim = ttsEchoSim(raw, said)
        return sim >= (if (tight) TTS_ECHO_SIM else TTS_ECHO_SIM_LATE)
    }

    private fun destroyRecognizer() {
        val r = recognizer
        recognizer = null
        recognizerOnDevice = false
        srActive = false
        if (r == null) return
        try {
            r.setRecognitionListener(null)
        } catch (e: Exception) {
            // 무시
        }
        try {
            r.cancel()
        } catch (e: Exception) {
            // 무시
        }
        try {
            r.destroy()
        } catch (e: Exception) {
            // 무시
        }
    }

    // =====================================================================
    //  권한 · 네트워크 · 인텐트 도우미
    // =====================================================================

    /** v232/v255 🎧 MediaProjection 화면/오디오 캡처 동의 창 (결과는 onActivityResult REQ_YT_CAPTURE)
     *  · v255: Android 14+ (API 34) 는 MediaProjectionConfig.createConfigForDefaultDisplay() 로 요청해
     *    '단일 앱' 선택 없이 '전체 화면'이 바로 기본으로 뜨게 한다 (Android 13 이하는 기존 호출 유지) */
    private fun launchYtProjectionConsent() {
        try {
            val mpm = getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            val consentIntent = if (Build.VERSION.SDK_INT >= 34) {
                mpm.createScreenCaptureIntent(MediaProjectionConfig.createConfigForDefaultDisplay())
            } else {
                mpm.createScreenCaptureIntent()
            }
            startActivityForResult(consentIntent, REQ_YT_CAPTURE)
        } catch (t: Throwable) {
            Log.w(TAG, "v232 MediaProjection 동의 화면 열기 실패: ${t.message}")
            dispatchYtAudioEvent("error", "consent-exc:" + t.javaClass.simpleName)
        }
    }

    /**
     * v241 🎧 캡처 포그라운드 서비스 시작 + 실패 코드 보고
     *  · Android 12+ 에서는 onActivityResult 직후 시작이 백그라운드 제한에 걸릴 수 있다(ForegroundServiceStartNotAllowedException)
     *    → 180ms 뒤(액티비티가 다시 앞에 온 뒤) 한 번 더 시도한다
     *  · 그래도 실패하면 원인 코드(svc-start:…)를 JS 로 보내 상태 배지에 「· E8」로 보인다
     */
    private fun startYtCaptureService(resultCode: Int, data: Intent, attempt: Int) {
        val ok = YoutubeAudioCaptureService.start(this, resultCode, data, ytCaptureLang, ytCaptureToLang, ytCaptureGemKey)
        if (ok) return
        val code = YoutubeAudioCaptureService.lastStartCode.ifBlank { "svc-start" }
        Log.w(TAG, "v241 YoutubeAudioCaptureService.start 실패 코드=$code (시도 $attempt)")
        if (code.contains("NotAllowed") && attempt < 2) {
            ui.postDelayed({
                try {
                    startYtCaptureService(resultCode, data, attempt + 1)
                } catch (t: Throwable) {
                    dispatchYtAudioEvent("error", "svc-start:" + t.javaClass.simpleName)
                }
            }, 180L)
            return
        }
        dispatchYtAudioEvent("error", code)
    }

    private fun hasMic(): Boolean =
        checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED

    private fun hasLocation(): Boolean =
        checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED ||
            checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED

    /** 위치 권한을 한 번 묻는다 (GPS 로 현지 국가 언어를 맞출 때 쓴다). */
    private fun askLocationIfNeeded() {
        if (hasLocation() || locRequestInFlight) return
        locAsked = true
        locRequestInFlight = true
        try {
            requestPermissions(
                arrayOf(
                    Manifest.permission.ACCESS_FINE_LOCATION,
                    Manifest.permission.ACCESS_COARSE_LOCATION
                ),
                REQ_LOC
            )
        } catch (e: Exception) {
            locRequestInFlight = false
            Log.w(TAG, "위치 권한 요청 실패: ${e.message}")
        }
    }

    private fun askMicIfNeeded() {
        if (hasMic()) {
            emit("mic", "granted" to true)
            return
        }
        if (micDenied) {
            // 한 번 거절했으면 다시 못 묻는다. 앱 설정 화면을 열어 준다.
            try {
                startActivity(
                    Intent(
                        Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        Uri.parse("package:$packageName")
                    ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                )
            } catch (e: Exception) {
                // 무시
            }
            return
        }
        if (micAsked) return
        micAsked = true
        try {
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), REQ_MIC)
        } catch (e: Exception) {
            Log.w(TAG, "권한 요청 실패: ${e.message}")
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        when (requestCode) {
            REQ_MIC -> {
                val granted = grantResults.isNotEmpty() &&
                    grantResults[0] == PackageManager.PERMISSION_GRANTED
                micDenied = !granted
                emit("mic", "granted" to granted)
                // getUserMedia(마이크) 요청이 이 결과를 기다리고 있었다면 정리한다
                resolvePendingMedia()
            }
            REQ_MEDIA -> resolvePendingMedia()
            REQ_YT_AUDIO_PERM -> {
                // v232 🎧 내부 오디오 캡처 — RECORD_AUDIO 를 허용하면 이어서 화면/오디오 캡처 동의 창을 연다
                val granted = grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED
                if (granted) launchYtProjectionConsent()
                else dispatchYtAudioEvent("denied", "")
            }
            REQ_BT -> {
                // v135: 블루투스 권한을 받았으면 다음 듣기부터 이어폰 마이크로 듣는다 (지금 라우팅은 걸지 않는다)
                WhisperSpeech.bluetoothMic = false
                /* v246 🎧 권한 결과 — 허용이면 S0(권한 필요) 안내를 지우고, 거부면 다시 S0 로 알린다 · 다음 요청을 위해 간격 초기화 */
                val btGranted = grantResults.isNotEmpty() &&
                    grantResults[0] == PackageManager.PERMISSION_GRANTED
                btPermAskedAt = 0L
                try { emit("micStatus", "code" to (if (btGranted) "" else "S0")) } catch (t: Throwable) { }
            }
            REQ_V372_PERM -> {
                // v372 🔐 필수 권한 시트 — 결과를 페이지에 알려 ✅/⬜ 를 다시 그린다
                // v387: 위치 권한이 허용됐으면 기다리던 navigator.geolocation 요청도 함께 풀어 준다
                try {
                    if (hasLocation()) { locDenied = false; locAsked = false; locRequestInFlight = false; resolvePendingGeo() }
                } catch (tGeo: Throwable) { }
                try { webView.evaluateJavascript("(function(){try{window.jb372PermChanged && window.jb372PermChanged();}catch(e){}})()", null) } catch (t: Throwable) { }
            }
            REQ_CONTACTS -> {
                // v375 📞 연락처 권한 결과 — 페이지 다이얼에 알려 허용이면 주소록을 바로 그린다
                val grantedC = grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED
                try { webView.evaluateJavascript("(function(){try{window.jb375OnContactsPerm && window.jb375OnContactsPerm(" + (if (grantedC) "true" else "false") + ");}catch(e){}})()", null) } catch (t: Throwable) { }
            }
            REQ_LOC -> {
                locRequestInFlight = false
                locAsked = false
                locDenied = !hasLocation()
                emit("loc", "granted" to hasLocation())
                resolvePendingGeo()
            }
            REQ_CAMERA_PICK -> {
                // v140: 📷 사진찍기 — 허용되면 이제 카메라를 열고, 거부되면 안내만 하고 사진 선택을 마친다
                val granted = grantResults.isNotEmpty() &&
                    grantResults[0] == PackageManager.PERMISSION_GRANTED
                val waiting = pendingCameraChooser
                pendingCameraChooser = false
                if (waiting) {
                    if (granted) {
                        startCameraCapture()
                    } else {
                        finishFileChooser(null)
                        Toast.makeText(this, "카메라 권한을 허용해야 사진을 찍을 수 있어요", Toast.LENGTH_SHORT).show()
                    }
                }
            }
            REQ_AIRPORT_FG -> {
                // v435 ✈️ 170번 공항 지오펜스 — 전면 위치 권한이 허용되면 등록하고 "항상 허용"을 한 번 더 안내
                if (AirportGeofenceManager.hasForegroundLocation(this)) {
                    afterAirportForegroundGranted()
                } else {
                    try { Toast.makeText(this, AirportGeofenceTexts.denied(airportLang435()), Toast.LENGTH_LONG).show() } catch (t: Throwable) { }
                }
            }
            REQ_AIRPORT_BG -> {
                // v435 ✈️ 170번 — "항상 허용"을 거절해도 전면 권한만으로 등록은 이미 되어 있다
                try { AirportGeofenceManager.register(this) } catch (t: Throwable) { }
            }
            REQ_LT_ALARM -> {
                // v179: 🔔 막차 1시간 전 알림 — Android 13+ 알림 권한을 허용하면 기다리던 예약을 바로 건다
                val granted = Build.VERSION.SDK_INT < 33 ||
                    (grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED)
                if (granted) {
                    val p = ltAlarmPending
                    if (p != null) {
                        ltPermAsked = false
                        setLtAlarmNow(p.first, p.second, p.third)
                    }
                }
            }
            else -> {
                // 블루투스 연결 권한 등은 결과만 받고 넘긴다
            }
        }
    }

    /** 실행 중 권한을 물어본 뒤, 기다리던 getUserMedia 요청을 허용/거절로 마무리한다. */
    private fun resolvePendingMedia() {
        val req = pendingMediaRequest ?: return
        pendingMediaRequest = null
        val granted = ArrayList<String>(2)
        for (r in req.resources ?: emptyArray()) {
            val ok = when (r) {
                PermissionRequest.RESOURCE_VIDEO_CAPTURE ->
                    checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED
                PermissionRequest.RESOURCE_AUDIO_CAPTURE ->
                    checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
                else -> false
            }
            if (ok) granted.add(r)
        }
        try {
            if (granted.isEmpty()) req.deny() else req.grant(granted.toTypedArray())
        } catch (e: Exception) {
            Log.w(TAG, "카메라/마이크 허용 처리 실패: ${e.message}")
        }
        emit("cam", "granted" to granted.isNotEmpty())
    }

    /** 위치 권한 답이 오면, 기다리던 페이지의 GPS 요청을 허용/거절로 마무리한다. */
    private fun resolvePendingGeo() {
        val cb = pendingGeoRequest ?: return
        val origin = pendingGeoOrigin
        pendingGeoRequest = null
        pendingGeoOrigin = null
        try {
            cb.invoke(origin, hasLocation(), false)
        } catch (e: Exception) {
            Log.w(TAG, "GPS 허용 처리 실패: ${e.message}")
        }
    }

    private fun isNetworkAvailable(): Boolean {
        val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as? ConnectivityManager ?: return true
        return try {
            val active = cm.activeNetwork ?: return false
            val caps = cm.getNetworkCapabilities(active) ?: return false
            caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
        } catch (e: Exception) {
            true
        }
    }

    /** 페이지의 바깥 링크를 기기 앱으로 연다 (구글 지도 앱·메일·전화). */
    private fun openExternal(uri: Uri): Boolean {
        val scheme = (uri.scheme ?: "").lowercase(Locale.ROOT)
        // v293: intent:// 링크는 Intent.parseUri(URI_INTENT_SCHEME) 로 해석해야 기기 앱이 열린다
        if (scheme == "intent") return openIntentScheme(uri.toString())
        return try {
            startActivity(Intent(Intent.ACTION_VIEW, uri).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            true
        } catch (e: Exception) {
            Log.w(TAG, "외부 링크 열기 실패 (${uri}): ${e.message}")
            false
        }
    }

    /**
     * v293 🗺️ intent://www.google.com/maps/...#Intent;scheme=https;package=com.google.android.apps.maps;...;end
     *   구글 지도 페이지가 넘기는 intent:// 링크를 해석해 지도 앱으로 열고,
     *   앱이 없으면 ① browser_fallback_url ② Play 스토어 ③ intent 안의 https 주소 순으로 폴백한다.
     *   실패해도 웹뷰가 그 URL 을 직접 로드해 net::ERR_UNKNOWN_URL_SCHEME 페이지를 띄우지 않게 호출부가 true 를 돌려준다.
     */
    private fun openIntentScheme(url: String): Boolean {
        return try {
            val i = Intent.parseUri(url, Intent.URI_INTENT_SCHEME)
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            try {
                startActivity(i)
                Log.i(TAG, "v293 intent 링크 열기: ${i.`package` ?: ""} $url")
                true
            } catch (t: ActivityNotFoundException) {
                val fb = try { i.getStringExtra("browser_fallback_url") } catch (e: Exception) { null }
                if (!fb.isNullOrBlank()) {
                    try { return openExternal(Uri.parse(fb)) } catch (e1: Exception) { Log.w(TAG, "intent fallback_url 열기 실패: ${e1.message}") }
                }
                val pkg = i.`package`
                if (!pkg.isNullOrBlank()) {
                    try {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=" + pkg)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        Log.i(TAG, "v293 intent → Play 스토어: $pkg")
                        return true
                    } catch (e2: Exception) {
                        try {
                            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=" + pkg)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                            return true
                        } catch (e3: Exception) { Log.w(TAG, "v293 intent Play 스토어 열기 실패: ${e3.message}") }
                    }
                }
                val data = try { i.dataString } catch (e4: Exception) { null }
                if (!data.isNullOrBlank() && (data.startsWith("http://") || data.startsWith("https://"))) {
                    try { return openExternal(Uri.parse(data)) } catch (e5: Exception) { Log.w(TAG, "v293 intent data 열기 실패: ${e5.message}") }
                }
                Log.w(TAG, "v293 intent 링크를 열 앱을 찾지 못했습니다: $url")
                false
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v293 intent 링크 해석 실패 ($url): ${t.message}")
            false
        }
    }

    /** v293: 지도 앱 스킴(intent:// · google.navigation: · geo:)을 기기 지도 앱으로 열고, 없으면 구글 지도 웹으로 폴백 */
    private fun openMapScheme(uri: Uri) {
        val scheme = (uri.scheme ?: "").lowercase(Locale.ROOT)
        val ok = if (scheme == "intent") openIntentScheme(uri.toString()) else openExternal(uri)
        if (ok) return
        try {
            val ssp = uri.schemeSpecificPart ?: ""
            val web = when (scheme) {
                "geo" -> {
                    val qi = ssp.indexOf('?')
                    val query = if (qi >= 0) ssp.substring(qi + 1) else ssp
                    "https://www.google.com/maps/search/?api=1&query=" + Uri.encode(query)
                }
                "google.navigation" -> "https://www.google.com/maps/dir/?api=1&destination=" + Uri.encode(ssp)
                else -> "https://www.google.com/maps/"
            }
            openExternal(Uri.parse(web))
            Log.i(TAG, "v293 지도 스킴 실패 → 웹 폴백: $web")
        } catch (t: Throwable) {
            Log.w(TAG, "v293 지도 웹 폴백 실패: ${t.message}")
        }
    }

    // =====================================================================
    //  v176 🛂 입국심사 사이트 인앱 브라우저
    //   · 입국신고서 사이트를 외부 크롬이 아니라 앱 안 전용 WebView 로 연다
    //   · 상단 줄 = 제목 · 📸 이 화면 바로 저장 · ✕ 닫기
    //   · 사이트에서 QR·PDF 를 내려받으면 DownloadListener 가 받아 data URL 로 바꿔
    //     페이지(window.jb176EntryFileSaved)로 넘긴다 → 입국심사 서류 칸에 자동 저장
    // =====================================================================

    private var entryDialog: Dialog? = null
    private var entryWebView: WebView? = null
    private var entryFileCallback: ValueCallback<Array<Uri>>? = null

    // v225 🛍️ 인앱 팝업 브라우저 (라이브 쇼핑·약국·면세 링크) — 외부 브라우저 대신 앱 안 WebView 다이얼로그
    private var appBrowserDialog: Dialog? = null
    private var appBrowserWebView: WebView? = null

    private fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()

    private fun showEntryWebView(url: String, title: String) {
        try {
            closeEntryWebView()
            val dlg = Dialog(this)
            dlg.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE)
            entryDialog = dlg

            val root = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setBackgroundColor(Color.WHITE)
            }
            val bar = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(10), dp(8), dp(8), dp(8))
                setBackgroundColor(Color.parseColor("#0F172A"))
            }
            fun barBtn(label: String, bg: Int, cb: () -> Unit): TextView = TextView(this).apply {
                text = label
                setTextColor(Color.WHITE)
                textSize = 12.5f
                gravity = Gravity.CENTER
                setPadding(dp(9), dp(7), dp(9), dp(7))
                setBackgroundColor(bg)
                isClickable = true
                isFocusable = true
                setOnClickListener { cb() }
            }
            val head = TextView(this).apply {
                text = if (title.isNotEmpty()) "🛂 $title" else "🛂 전자입국신고"
                setTextColor(Color.WHITE)
                textSize = 14f
                maxLines = 1
                ellipsize = TextUtils.TruncateAt.END
                setPadding(dp(2), 0, dp(6), 0)
                layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
            }

            val wv = WebView(this)
            entryWebView = wv
            val st = wv.settings
            st.javaScriptEnabled = true
            st.domStorageEnabled = true             // 사이트 로그인 상태 유지
            st.databaseEnabled = true
            st.setSupportZoom(true)
            st.builtInZoomControls = true
            st.displayZoomControls = false
            st.loadWithOverviewMode = true
            st.useWideViewPort = true
            st.javaScriptCanOpenWindowsAutomatically = true
            st.mixedContentMode = WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE
            // 사이트가 WebView 를 막는 경우가 있어 UA 의 '; wv' 표시만 지운다
            try { st.userAgentString = (st.userAgentString ?: "").replace("; wv", "") } catch (e: Exception) { }
            try {
                CookieManager.getInstance().setAcceptCookie(true)
                CookieManager.getInstance().setAcceptThirdPartyCookies(wv, true)
            } catch (e: Exception) { }

            val saveBtn = barBtn("📸 이 화면 바로 저장", Color.parseColor("#FF7B32")) {
                entryCaptureScreen(wv)
            }
            val closeBtn = barBtn("✕ 닫기", Color.parseColor("#334155")) { closeEntryWebView() }
            bar.addView(head)
            bar.addView(saveBtn)
            bar.addView(closeBtn)

            wv.webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                    val u = request?.url ?: return false
                    val scheme = (u.scheme ?: "").lowercase(Locale.ROOT)
                    // 안에서 계속 (로그인 · 캡챠 · 동의 화면 · QR 페이지)
                    if (scheme == "http" || scheme == "https" || scheme == "about" || scheme == "blob" || scheme == "data") return false
                    // v293: intent:// · google.navigation: · geo: → 기기 지도 앱/브라우저로 (웹뷰에 ERR_UNKNOWN_URL_SCHEME 페이지를 띄우지 않는다)
                    if (scheme == "intent" || scheme == "google.navigation" || scheme == "geo") { openMapScheme(u); return true }
                    // 카카오톡·전화·앱 열기 같은 바깥 앱 요청만 기기 앱으로 넘긴다
                    return openExternal(u)
                }

                @Deprecated("API 24 미만 호출 — minSdk 24 라 위 함수만 쓴다")
                override fun shouldOverrideUrlLoading(view: WebView?, u: String?): Boolean {
                    val s = u ?: ""
                    if (s.startsWith("http") || s.startsWith("about:") || s.startsWith("blob:") || s.startsWith("data:")) return false
                    val v293lo = s.lowercase(Locale.ROOT)
                    if (v293lo.startsWith("intent:") || v293lo.startsWith("google.navigation:") || v293lo.startsWith("geo:")) {
                        try { openMapScheme(Uri.parse(s)) } catch (e: Exception) { }
                        return true
                    }
                    return try { openExternal(Uri.parse(s)) } catch (e: Exception) { true }
                }

                /* v178: 전자입국신고를 마치고 QR 이 화면에 뜨는 순간 — 자동으로 한 장 떠서
                   '입국서류 문서 저장'에 바로 넣는다 (준 요청 2026-12-17).
                   같은 주소는 한 번만 저장하고, QR 이 없는 화면은 건드리지 않는다. */
                override fun onPageFinished(view: WebView?, u: String?) {
                    super.onPageFinished(view, u)
                    try { maybeAutoSaveEntryQr(view, u) } catch (t: Throwable) {
                        Log.w(TAG, "QR 자동 저장 확인 실패: ${t.message}")
                    }
                }
            }
            wv.webChromeClient = object : WebChromeClient() {
                override fun onShowFileChooser(
                    view: WebView?,
                    callback: ValueCallback<Array<Uri>>?,
                    params: FileChooserParams?
                ): Boolean {
                    if (callback == null) return false
                    try { entryFileCallback?.onReceiveValue(null) } catch (e: Exception) { }
                    entryFileCallback = callback
                    return startEntryFilePicker()
                }
            }
            wv.addJavascriptInterface(EntryBridge(), "JbEntryBridge")
            // 사이트에서 QR 이미지 · PDF 를 누르면 여기로 들어온다
            wv.setDownloadListener(DownloadListener { dUrl, _userAgent, contentDisposition, mimetype, _ ->
                try {
                    entryHandleDownload(dUrl ?: "", mimetype, contentDisposition)
                } catch (t: Throwable) {
                    Log.w(TAG, "입국서류 내려받기 실패: ${t.message}")
                }
            })

            root.addView(bar, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
            root.addView(wv, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
            dlg.setContentView(root)
            dlg.setOnDismissListener {
                try { entryWebView?.stopLoading() } catch (e: Exception) { }
                try { entryWebView?.destroy() } catch (e: Exception) { }
                entryWebView = null
                entryDialog = null
            }
            dlg.window?.setLayout(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
            dlg.window?.setBackgroundDrawableResource(android.R.color.white)
            dlg.show()
            wv.loadUrl(url)
        } catch (t: Throwable) {
            Log.w(TAG, "입국심사 인앱 브라우저 열기 실패: ${t.message}")
            // 앱 안에서 못 열면 예전처럼 외부 브라우저로 (사용자가 아무것도 못 하는 일이 없게)
            try { openExternal(Uri.parse(url)) } catch (e2: Exception) { }
        }
    }

    private fun closeEntryWebView() {
        try { entryFileCallback?.onReceiveValue(null) } catch (e: Exception) { }
        entryFileCallback = null
        val wv = entryWebView
        entryWebView = null
        try { wv?.stopLoading() } catch (e: Exception) { }
        try { wv?.destroy() } catch (e: Exception) { }
        val dlg = entryDialog
        entryDialog = null
        try { dlg?.dismiss() } catch (e: Exception) { }
    }

    // =====================================================================
    //  v225 🛍️ 인앱 팝업 브라우저 — 라이브 쇼핑·약국·면세 링크
    //   · v233: 주소창(직접 입력·검색) + 🌐 자동 번역 ON/OFF + 앱 언어로 번역
    //   · 상단 줄 = ← 뒤로(기록 없으면 닫기) · 제목 · 🌐 자동 번역 ON/OFF · ✕ 닫기
    //   · 둘째 줄 = 주소/검색어 입력칸 + 이동 (taobao.com → https://taobao.com · 검색어 → Google 검색)
    //   · 뒤로 가기 한 번 — 페이지 안에 뒤로 갈 기록이 있으면 한 칸 뒤로, 없으면 닫아서 라이브로 복귀
    //   · 🌐 자동 번역 — 전용 JavascriptInterface(JbTrBridge)가 Kotlin HttpURLConnection 으로
    //     translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=...&dt=t 를 불러
    //     외부 사이트의 CORS·CSP 를 피해 화면 글자를 앱 언어로 바꾼다 (끄면 원문 복원)
    // =====================================================================
    private fun showAppBrowser(url: String, title: String) = showAppBrowser(url, title, "")

    private fun showAppBrowser(url: String, title: String, targetLang: String) { showAppBrowser(url, title, targetLang, false) }

    private fun showAppBrowser(url: String, title: String, targetLang: String, shop: Boolean) { showAppBrowser(url, title, targetLang, shop, false) }

    /* v383: noTranslate = true 면 이 페이지에서는 자동 번역을 켜지 않는다 (클룩 원터치 전용 · 일반 웹 기본값은 그대로 ON) */
    private fun showAppBrowser(url: String, title: String, targetLang: String, shop: Boolean, noTranslate: Boolean) {
        try {
            closeAppBrowser()
            /* v365 (#16): targetSdk 36 예측형 뒤로 가기에서 KEYCODE_BACK 이 오지 않아 창이 통째로 닫히던 문제 -
               ComponentDialog + OnBackPressedCallback 으로 뒤로 가기를 받아 wv.canGoBack() 이면 한 칸 뒤로, 더 갈 곳이 없을 때만 닫는다 */
            val dlg = ComponentDialog(this)
            dlg.requestWindowFeature(android.view.Window.FEATURE_NO_TITLE)
            appBrowserDialog = dlg
            val root = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                setBackgroundColor(Color.WHITE)
            }
            /* v374: 인앱 브라우저 상단 바 1줄 통합 — [←] [주소창 + (이동)] [✕] · 상태바 아래 잘리던 윗줄 제거 */
            val bar = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(6), dp(8), dp(6), dp(8))
                setBackgroundColor(Color.parseColor("#0F172A"))
            }
            val wv = WebView(this)
            appBrowserWebView = wv
            /* v365 (#15): 인앱 브라우저 웹 화면 전체(예약·제휴 도메인 포함) 기본 자동 번역 ON — v359 예약 도메인 예외 제거
               v383: noTranslate(클룩 원터치)일 때만 OFF 로 시작 · 사용자가 🌐 버튼으로 직접 켜면 그때부터 번역 */
            val trLockedOff = noTranslate
            var trOn = !noTranslate
            var trTouched = false
            val trTl = v233TrLang(targetLang)
            val addrEdit = EditText(this).apply {
                setTextColor(Color.WHITE)
                setHintTextColor(Color.parseColor("#94A3B8"))
                hint = if (trTl == "ko") "주소 또는 검색어 (예: taobao.com)" else "URL or search (e.g. taobao.com)"
                textSize = 13.5f
                isSingleLine = true
                inputType = android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_VARIATION_URI
                imeOptions = android.view.inputmethod.EditorInfo.IME_ACTION_GO
                setPadding(dp(10), dp(8), dp(10), dp(8))
                background = null
                includeFontPadding = false
                minHeight = dp(34)
                setSelectAllOnFocus(false)
                layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
            }
            /* v374: 「이동」은 한 줄 고정 + 좌우 여백 넉넉한 둥근 알약 버튼 (세로 줄바꿈·잘림 방지) */
            val goBtn = TextView(this).apply {
                text = "이동"
                setTextColor(Color.WHITE)
                textSize = 12.5f
                gravity = Gravity.CENTER
                isSingleLine = true
                maxLines = 1
                includeFontPadding = false
                minWidth = dp(46)
                minHeight = dp(34)
                setPadding(dp(12), dp(6), dp(12), dp(6))
                background = android.graphics.drawable.GradientDrawable().apply {
                    setColor(Color.parseColor("#F97316"))
                    cornerRadius = dp(17).toFloat()
                }
                isClickable = true
                isFocusable = true
                layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { leftMargin = dp(4) }
            }
            /* v311: 링크를 연 화면에서 이전 화면으로 돌아갈 버튼을 글자로 또렷하게 — AI 쇼핑 링크면 '← AI 쇼핑으로' */
            val backWord = when {
                shop && trTl == "ko" -> "← AI 쇼핑으로"
                shop && trTl == "en" -> "← AI Shopping"
                shop && trTl == "ja" -> "← AIショップ"
                shop && trTl == "zh-CN" -> "← AI购物"
                shop && trTl == "th" -> "← ช้อป AI"
                shop && trTl == "vi" -> "← Mua sắm AI"
                shop && trTl == "es" -> "← Compras IA"
                trTl == "ko" -> "← 뒤로"
                trTl == "en" -> "← Back"
                trTl == "ja" -> "← 戻る"
                trTl == "zh-CN" -> "← 返回"
                trTl == "th" -> "← กลับ"
                trTl == "vi" -> "← Quay lại"
                trTl == "es" -> "← Atrás"
                else -> "← 뒤로"
            }
            val backBtn = TextView(this).apply {
                /* v374: 1줄 헤더 — 화살표만 [←] (설명은 contentDescription) */
                text = "←"
                setTextColor(Color.WHITE)
                textSize = 19f
                gravity = Gravity.CENTER
                includeFontPadding = false
                minWidth = dp(36)
                minHeight = dp(36)
                setPadding(dp(6), 0, dp(6), 0)
                background = android.graphics.drawable.GradientDrawable().apply {
                    setColor(Color.parseColor(if (shop) "#F97316" else "#334155"))
                    cornerRadius = dp(18).toFloat()
                }
                isClickable = true
                isFocusable = true
                isSingleLine = true
                contentDescription = backWord.replace("←", "").trim()
                setOnClickListener {
                    try {
                        if (wv.canGoBack()) wv.goBack() else closeAppBrowser()
                    } catch (e: Exception) { closeAppBrowser() }
                }
            }
            /* v374: 자동 번역 토글은 주소 알약 안의 작은 지구본 아이콘으로 (기본 ON 유지) */
            val trBtn = TextView(this).apply {
                textSize = 15f
                setTextColor(Color.WHITE)
                gravity = Gravity.CENTER
                includeFontPadding = false
                minWidth = dp(30)
                minHeight = dp(30)
                setPadding(dp(4), 0, dp(4), 0)
                isClickable = true
                isFocusable = true
                contentDescription = "🌐 자동 번역"
                layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { leftMargin = dp(4) }
            }
            fun v233PaintTr() {
                trBtn.text = if (trOn) "🌐" else "🌐̶"
                trBtn.alpha = if (trOn) 1f else 0.45f
                trBtn.setTextColor(if (trOn) Color.parseColor("#FDBA74") else Color.parseColor("#94A3B8"))
            }
            v233PaintTr()
            trBtn.setOnClickListener {
                trOn = !trOn
                trTouched = true
                v233PaintTr()
                try { wv.evaluateJavascript(v233TrScript(trOn, trTl), null) } catch (e: Exception) { }
            }
            val closeBtn = TextView(this).apply {
                text = "✕"
                setTextColor(Color.WHITE)
                textSize = 15f
                gravity = Gravity.CENTER
                includeFontPadding = false
                minWidth = dp(36)
                minHeight = dp(36)
                setPadding(dp(6), 0, dp(6), 0)
                background = android.graphics.drawable.GradientDrawable().apply {
                    setColor(Color.parseColor("#334155"))
                    cornerRadius = dp(18).toFloat()
                }
                isClickable = true
                isFocusable = true
                contentDescription = if (trTl == "ko") "닫기" else "Close"
                layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { leftMargin = dp(4) }
                setOnClickListener { closeAppBrowser() }
            }
            /* v374: 주소창 + (이동) 을 한 알약 안에 — 1줄 헤더의 가운데 */
            val addrRow = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(4), dp(2), dp(3), dp(2))
                background = android.graphics.drawable.GradientDrawable().apply {
                    setColor(Color.parseColor("#1E293B"))
                    cornerRadius = dp(19).toFloat()
                }
                layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply { leftMargin = dp(5); rightMargin = dp(2) }
            }
            val v233Go = {
                val raw = addrEdit.text?.toString() ?: ""
                val target = v233BrowserTarget(raw)
                if (target.isNotEmpty()) {
                    try {
                        addrEdit.clearFocus()
                        val imm = getSystemService(Context.INPUT_METHOD_SERVICE) as? android.view.inputmethod.InputMethodManager
                        imm?.hideSoftInputFromWindow(addrEdit.windowToken, 0)
                    } catch (e: Exception) { }
                    try { addrEdit.setText(target) } catch (e: Exception) { }
                    wv.loadUrl(target)
                }
            }
            goBtn.setOnClickListener { v233Go() }
            addrEdit.setOnEditorActionListener { _, actionId, event ->
                if (actionId == android.view.inputmethod.EditorInfo.IME_ACTION_GO ||
                    (event != null && event.keyCode == android.view.KeyEvent.KEYCODE_ENTER && event.action == android.view.KeyEvent.ACTION_DOWN)
                ) {
                    v233Go()
                    true
                } else false
            }
            try { addrEdit.setText(url) } catch (e: Exception) { }
            val st = wv.settings
            st.javaScriptEnabled = true
            st.domStorageEnabled = true
            st.databaseEnabled = true
            st.setSupportZoom(true)
            st.builtInZoomControls = true
            st.displayZoomControls = false
            st.loadWithOverviewMode = true
            st.useWideViewPort = true
            st.javaScriptCanOpenWindowsAutomatically = true
            st.mixedContentMode = WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE
            try { st.userAgentString = (st.userAgentString ?: "").replace("; wv", "") } catch (e: Exception) { }
            try {
                CookieManager.getInstance().setAcceptCookie(true)
                CookieManager.getInstance().setAcceptThirdPartyCookies(wv, true)
            } catch (e: Exception) { }
            try { wv.addJavascriptInterface(JbTrBridge(), "JbTrBridge") } catch (e: Exception) { }
            wv.webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                    val u = request?.url ?: return false
                    val scheme = (u.scheme ?: "").lowercase(Locale.ROOT)
                    if (scheme == "http" || scheme == "https" || scheme == "about" || scheme == "blob" || scheme == "data") return false
                    // v293: intent:// · google.navigation: · geo: → 기기 지도 앱/브라우저로 (웹뷰에 ERR_UNKNOWN_URL_SCHEME 페이지를 띄우지 않는다)
                    if (scheme == "intent" || scheme == "google.navigation" || scheme == "geo") { openMapScheme(u); return true }
                    return openExternal(u)
                }

                @Deprecated("API 24 미만 호출 — minSdk 24 라 위 함수만 쓴다")
                override fun shouldOverrideUrlLoading(view: WebView?, u: String?): Boolean {
                    val s = u ?: ""
                    if (s.startsWith("http") || s.startsWith("about:") || s.startsWith("blob:") || s.startsWith("data:")) return false
                    val v293lo = s.lowercase(Locale.ROOT)
                    if (v293lo.startsWith("intent:") || v293lo.startsWith("google.navigation:") || v293lo.startsWith("geo:")) {
                        try { openMapScheme(Uri.parse(s)) } catch (e: Exception) { }
                        return true
                    }
                    return try { openExternal(Uri.parse(s)) } catch (e: Exception) { true }
                }

                override fun onPageStarted(view: WebView?, u: String?, favicon: Bitmap?) {
                    super.onPageStarted(view, u, favicon)
                    try { if (!addrEdit.hasFocus()) addrEdit.setText(u ?: "") } catch (e: Exception) { }
                    /* v365 (#15): 사용자가 직접 토글하지 않았으면 어느 도메인이든 자동 번역 기본 ON 유지 */
                    try {
                        if (!trTouched && !trOn && !trLockedOff) { trOn = true; v233PaintTr() }
                    } catch (e: Exception) { }
                }

                override fun doUpdateVisitedHistory(view: WebView?, u: String?, isReload: Boolean) {
                    super.doUpdateVisitedHistory(view, u, isReload)
                    try { if (!addrEdit.hasFocus()) addrEdit.setText(u ?: "") } catch (e: Exception) { }
                }

                override fun onPageFinished(view: WebView?, u: String?) {
                    super.onPageFinished(view, u)
                    try { if (!addrEdit.hasFocus()) addrEdit.setText(u ?: "") } catch (e: Exception) { }
                    val su = (u ?: "").lowercase(Locale.ROOT)
                    if (su.startsWith("http") && !(trLockedOff && !trTouched)) {
                        try { wv.evaluateJavascript(v233TrScript(trOn, trTl), null) } catch (e: Exception) { }
                    }
                }
            }
            wv.webChromeClient = object : WebChromeClient() {
                override fun onShowFileChooser(view: WebView?, callback: ValueCallback<Array<Uri>>?, params: FileChooserParams?): Boolean {
                    try { callback?.onReceiveValue(null) } catch (e: Exception) { }
                    return false
                }
            }
            wv.setDownloadListener(DownloadListener { dUrl, _ua, _cd, _mt, _ ->
                try { if (!dUrl.isNullOrBlank()) openExternal(Uri.parse(dUrl)) } catch (t: Throwable) { Log.w(TAG, "v225 인앱 브라우저 내려받기 실패: ${t.message}") }
            })
            bar.addView(backBtn)
            addrRow.addView(trBtn)
            addrRow.addView(addrEdit)
            addrRow.addView(goBtn)
            bar.addView(addrRow)
            bar.addView(closeBtn)
            root.addView(bar, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
            root.addView(wv, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
            dlg.setContentView(root)
            dlg.setCanceledOnTouchOutside(false)
            // v365 (#16): 뒤로 가기 — 페이지 안에 뒤로 갈 기록이 있으면 한 칸 뒤로, 없을 때만 닫아서 이전 화면으로 복귀
            //   (예측형 뒤로 가기에서도 받도록 OnBackPressedCallback 사용 · 예전 KEYCODE_BACK setOnKeyListener 는 제거)
            try {
                dlg.onBackPressedDispatcher.addCallback(dlg, object : OnBackPressedCallback(true) {
                    override fun handleOnBackPressed() {
                        try {
                            val w = appBrowserWebView
                            if (w != null && w.canGoBack()) w.goBack() else closeAppBrowser()
                        } catch (e: Exception) { closeAppBrowser() }
                    }
                })
            } catch (e: Exception) { Log.w(TAG, "v365 뒤로 가기 콜백 등록 실패: ${e.message}") }
            dlg.setOnDismissListener {
                try { appBrowserWebView?.stopLoading() } catch (e: Exception) { }
                try { appBrowserWebView?.destroy() } catch (e: Exception) { }
                appBrowserWebView = null
                appBrowserDialog = null
                /* v311: AI 쇼핑 링크를 닫으면 메인 화면에 알려 이전 결과 카드 화면을 그대로 되살린다 */
                if (shop) {
                    try { webView.evaluateJavascript("window.jb311AfterLinkReturn&&window.jb311AfterLinkReturn()", null) } catch (e: Exception) { }
                }
            }
            dlg.window?.setLayout(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)
            dlg.window?.setBackgroundDrawableResource(android.R.color.white)
            /* v311: Android 15+ 엣지투엣지에서도 상단 ← / 🌐 / ✕ 줄이 상태바·내비게이션 바에 가리지 않게 인셋 패딩 */
            if (Build.VERSION.SDK_INT >= 30) {
                try { dlg.window?.setDecorFitsSystemWindows(false) } catch (e: Exception) { }
                try {
                    root.setOnApplyWindowInsetsListener { v, insets ->
                        val bars = insets.getInsets(
                            android.view.WindowInsets.Type.systemBars() or
                            android.view.WindowInsets.Type.displayCutout() or
                            android.view.WindowInsets.Type.ime()
                        )
                        v.setPadding(0, bars.top, 0, bars.bottom)
                        insets
                    }
                } catch (e: Exception) { }
            }
            dlg.show()
            try { root.requestApplyInsets() } catch (e: Exception) { }
            wv.loadUrl(if (url.isBlank()) "about:blank" else url)
        } catch (t: Throwable) {
            Log.w(TAG, "v225 인앱 브라우저 열기 실패: ${t.message}")
            try { if (url.isNotBlank()) openExternal(Uri.parse(url)) } catch (e2: Exception) { }
        }
    }

    /** v233: 화면 언어 코드(ko·en·ja·zh·th·vi·es)를 구글 번역 tl 코드로 (zh → zh-CN) */
    private fun v233TrLang(code: String): String {
        val c = (code ?: "").trim().lowercase(Locale.ROOT)
        return when {
            c.startsWith("zh") -> "zh-CN"
            c == "ko" || c == "en" || c == "ja" || c == "th" || c == "vi" || c == "es" -> c
            else -> "ko"
        }
    }

    /* v365 (#15): v359IsBookingHost() 예약·제휴 도메인 자동 번역 OFF 예외 제거 — 모든 웹 화면 자동 번역 기본 ON */

    /** v233: 주소창에 친 글자 → 이동할 URL. http(s) 는 그대로, 도메인이면 https:// 를 붙이고, 그 밖의 검색어는 Google 검색. */
    private fun v233BrowserTarget(raw: String): String {
        val s = (raw ?: "").trim()
        if (s.isEmpty()) return ""
        val scheme = Regex("^([a-zA-Z][a-zA-Z0-9+.-]*)://").find(s)
        if (scheme != null) {
            val sc = scheme.groupValues[1].lowercase(Locale.ROOT)
            if (sc == "http" || sc == "https") return s
            return "https://www.google.com/search?q=" + Uri.encode(s)
        }
        val noSpace = !s.contains(" ") && !s.contains("\n")
        val host = Regex("^[A-Za-z0-9][A-Za-z0-9.-]*\\.[A-Za-z]{2,}(:\\d+)?([/?#].*)?$").matches(s) ||
            Regex("^\\d{1,3}(\\.\\d{1,3}){3}(:\\d+)?([/?#].*)?$").matches(s) ||
            s.startsWith("localhost", ignoreCase = true)
        if (noSpace && host) return "https://$s"
        return "https://www.google.com/search?q=" + Uri.encode(s)
    }

    /** v233: 구글 번역 응답(gtx·clients5)을 한 덩어리 번역문으로 — index.html gtxParse 와 같은 모양 처리
     *  v359 수정: gtx 응답은 [[["번역문","원문",...], ...], null, "en", null, null, null, 0.94, null, [["en"],[0.94],["en"]]]
     *  처럼 번역문이 a[0] 에만 있다. 예전에는 a 전체를 돌아 a[7] 의 언어 코드·신뢰도 숫자까지 붙었다("부산en0.94626474en").
     *  이제는 a[0] 의 각 문장 항목에서 0번(번역문) 문자열만 꺼낸다. */
    private fun v233ParseGtx(a: JSONArray): String {
        if (a.length() == 0) return ""
        var flat = true
        for (i in 0 until a.length()) { if (a.opt(i) !is String) { flat = false; break } }
        if (flat) {
            val sb = StringBuilder()
            for (i in 0 until a.length()) { if (i > 0) sb.append(' '); sb.append(a.optString(i)) }
            return sb.toString().trim()
        }
        val sb = StringBuilder()
        val seg = a.optJSONArray(0)
        if (seg != null) {
            if (seg.length() > 0 && seg.opt(0) is JSONArray) {
                for (j in 0 until seg.length()) {
                    val s = seg.optJSONArray(j) ?: continue
                    val t = s.optString(0, "")
                    if (t.isNotEmpty()) sb.append(t)
                }
            } else if (seg.opt(0) is String) {
                sb.append(seg.optString(0, ""))
            }
        }
        return sb.toString().trim()
    }

    /** v233: 한 덩어리 글을 구글 번역으로
     *  v365 (#15): translate.googleapis.com(gtx) 봇 차단이 잦아 clients5.google.com/translate_a/t 를 1순위로, gtx · clients5 single 은 폴백 */
    private fun v233TranslateText(text: String, tl: String): String? {
        val enc = Uri.encode(text)
        val lt = Uri.encode(tl)
        val urls = v233TranslateUrls(enc, lt)
        for (u in urls) {
            var conn: HttpURLConnection? = null
            try {
                conn = (URL(u).openConnection() as HttpURLConnection).apply {
                    connectTimeout = 3500
                    readTimeout = 4500
                    setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14) JuneBee")
                    setRequestProperty("Accept", "application/json")
                }
                val code = conn.responseCode
                val body = if (code in 200..299) conn.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() } else ""
                if (body.isBlank() || body.trimStart().startsWith("<")) continue
                val t = v233ParseGtx(JSONArray(body))
                if (t.isNotEmpty() && t != "null") return t
            } catch (t: Throwable) {
                Log.w(TAG, "v233 페이지 번역 실패: ${t.message}")
            } finally {
                try { conn?.disconnect() } catch (e: Exception) { }
            }
        }
        return null
    }

    /** v365 (#15): 인앱 브라우저 번역 주소 순서 — 1순위 clients5.google.com/translate_a/t · 2순위 gtx · 3순위 clients5 single */
    private fun v233TranslateUrls(enc: String, lt: String): List<String> = listOf(
        "https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=auto&tl=$lt&q=$enc",
        "https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=auto&tl=$lt&q=$enc",
        "https://clients5.google.com/translate_a/single?client=dict-chrome-ex&dt=t&sl=auto&tl=$lt&q=$enc"
    )

    /** v233: 인앱 브라우저 자동 번역 스크립트 — 설치돼 있으면 그대로 두고, 마지막에 jbTrSet(on, tl) 만 부른다 */
    private fun v233TrScript(on: Boolean, tl: String): String {
        val tlQ = JSONObject.quote(v233TrLang(tl))
        return V233_TR_JS + "\n;try{ if(window.jbTrSet) window.jbTrSet(" + (if (on) "true" else "false") + "," + tlQ + "); }catch(e){}"
    }

    /** v233 🌐 인앱 브라우저 자동 번역 다리 — 외부 사이트의 CORS·CSP 를 피해 Kotlin HttpURLConnection 으로 번역한다 */
    private inner class JbTrBridge {
        private val cache = java.util.concurrent.ConcurrentHashMap<String, String>()
        @JavascriptInterface
        fun translateBatch(jsonArrayStr: String?, tl: String?): String {
            val out = JSONArray()
            try {
                val lang = v233TrLang(tl ?: "ko")
                val arr = JSONArray(if (jsonArrayStr.isNullOrBlank()) "[]" else jsonArrayStr)
                var ok = 0
                var fail = 0
                for (i in 0 until arr.length()) {
                    val s = arr.optString(i, "")
                    if (s.isBlank()) { out.put(""); continue }
                    val key = lang + "|" + s
                    val hit = cache[key]
                    if (hit != null) { out.put(hit); continue }
                    /* v365 (#15): 조기 포기 완화 — 2건 실패 만에 포기하지 않고 4건까지는 다음 문장으로 계속 시도한다 */
                    if (fail >= 4 && ok == 0) { out.put(s); continue }
                    val tr = try { v233TranslateText(s, lang) } catch (t: Throwable) { null }
                    if (!tr.isNullOrBlank()) {
                        ok++
                        if (cache.size > 4000) { try { cache.clear() } catch (e: Exception) { } }
                        cache[key] = tr
                        out.put(tr)
                    } else {
                        fail++
                        out.put(s)
                    }
                }
            } catch (t: Throwable) {
                Log.w(TAG, "v233 translateBatch: ${t.message}")
            }
            return out.toString()
        }
    }

    private fun closeAppBrowser() {
        val wv = appBrowserWebView
        appBrowserWebView = null
        try { wv?.stopLoading() } catch (e: Exception) { }
        try { wv?.destroy() } catch (e: Exception) { }
        val dlg = appBrowserDialog
        appBrowserDialog = null
        try { dlg?.dismiss() } catch (e: Exception) { }
    }

    /** 입국사이트 안의 파일 선택(여권 사진 올리기 등) — 문서 선택기로 연다. */
    private fun startEntryFilePicker(): Boolean {
        val pick = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "*/*"
        }
        return try {
            startActivityForResult(Intent.createChooser(pick, "파일 선택"), REQ_ENTRY_PICK)
            true
        } catch (e: Exception) {
            Log.w(TAG, "입국사이트 파일 선택기 열기 실패: ${e.message}")
            try { entryFileCallback?.onReceiveValue(null) } catch (e2: Exception) { }
            entryFileCallback = null
            false
        }
    }

    private fun finishEntryFilePicker(uri: Uri?) {
        val cb = entryFileCallback
        entryFileCallback = null
        try { cb?.onReceiveValue(if (uri != null) arrayOf(uri) else null) } catch (e: Exception) {
            Log.w(TAG, "입국사이트 파일 콜백 오류: ${e.message}")
        }
    }

    // v178: 전자입국신고 QR 자동 저장 — 이미 저장한 주소는 다시 저장하지 않는다
    private val entryQrCaptured = HashSet<String>()
    private var entryQrPending = false

    /** 화면에 QR 이 보이나 — QR 그림·'QR' 글자 단서를 찾는다 (없으면 아무 것도 하지 않는다). */
    private fun maybeAutoSaveEntryQr(view: WebView?, url: String?) {
        val wv = view ?: return
        val key = (url ?: "").trim()
        if (key.isEmpty()) return
        if (key in entryQrCaptured || entryQrPending) return
        val js = "(function(){try{" +
            "var hit=false,i;" +
            "var all=document.querySelectorAll('img,canvas,svg,object,iframe');" +
            "for(i=0;i<all.length;i++){var e=all[i];" +
            "var s=String((e.getAttribute&&e.getAttribute('src'))||'')+' '+String((e.getAttribute&&e.getAttribute('alt'))||'')+' '+String(e.id||'')+' '+String(e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className||'');" +
            "if(/qr|qrcode|qr-code|입국|신고/i.test(s)){hit=true;break;}}" +
            "if(!hit){var t=((document.body&&document.body.innerText)||'').slice(0,20000);" +
            "if(/QR|큐알/.test(t)) hit=true;}" +
            "return hit?'1':'0';" +
            "}catch(e){return '0';}})()"
        entryQrPending = true
        try {
            wv.evaluateJavascript(js) { r ->
                entryQrPending = false
                val hit = r != null && r.contains("1")
                if (!hit) return@evaluateJavascript
                if (key in entryQrCaptured) return@evaluateJavascript
                entryQrCaptured.add(key)
                // QR 그림이 다 그려질 때까지 조금 기다렸다가 한 장 뜬다
                ui.postDelayed({
                    try {
                        entryCaptureScreen(wv, "전자입국신고 QR")
                    } catch (t: Throwable) {
                        Log.w(TAG, "QR 자동 저장 실패: ${t.message}")
                    }
                }, 900L)
            }
        } catch (t: Throwable) {
            entryQrPending = false
            Log.w(TAG, "QR 확인 JS 실패: ${t.message}")
        }
    }

    /** 📸 이 화면 바로 저장 — 지금 보이는 WebView 화면을 JPEG 으로 떠서 입국서류로 넘긴다. */
    private fun entryCaptureScreen(wv: WebView, label: String? = null) {
        ui.post {
            try {
                val w = wv.width.coerceAtLeast(1)
                val h = wv.height.coerceAtLeast(1)
                val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
                wv.draw(Canvas(bmp))
                val out = ByteArrayOutputStream()
                bmp.compress(Bitmap.CompressFormat.JPEG, 92, out)
                bmp.recycle()
                val b64 = Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP)
                val base = if (!label.isNullOrBlank()) label else "전자입국신고 화면"
                val name = base + " " + SimpleDateFormat("MMdd_HHmm", Locale.US).format(Date()) + ".jpg"
                entryDeliverFile("data:image/jpeg;base64,$b64", name)
            } catch (t: Throwable) {
                Log.w(TAG, "입국심사 화면 저장 실패: ${t.message}")
                Toast.makeText(this, "화면을 저장하지 못했어요", Toast.LENGTH_SHORT).show()
            }
        }
    }

    /**
     * 사이트의 내려받기(data: · blob: · http) 를 가로채 data URL 로 바꿔 페이지에 넘긴다.
     * data:/blob: 은 이미 페이지 안에 있는 자료라 그대로(blob 은 JS 로 읽어서) 넘긴다.
     */
    private fun entryHandleDownload(url: String, mimetype: String?, contentDisposition: String?) {
        val u = url.trim()
        if (u.isEmpty()) return
        if (u.startsWith("data:")) {
            entryDeliverFile(u, entryFileName(contentDisposition, mimetype, u))
            return
        }
        if (u.startsWith("blob:")) {
            val wv = entryWebView
            if (wv == null) {
                entryDeliverFile("", entryFileName(contentDisposition, mimetype, u))
                return
            }
            val name = JSONObject.quote(entryFileName(contentDisposition, mimetype, u))
            val js = "(function(){try{var u=" + JSONObject.quote(u) + ";var n=" + name + ";" +
                "fetch(u).then(function(r){return r.blob();}).then(function(b){" +
                "var fr=new FileReader();fr.onload=function(){try{JbEntryBridge.saved(String(fr.result||''),n);}catch(e){}};" +
                "fr.onerror=function(){try{JbEntryBridge.saved('',n);}catch(e){}};fr.readAsDataURL(b);" +
                "}).catch(function(){try{JbEntryBridge.saved('',n);}catch(e){}});" +
                "}catch(e){try{JbEntryBridge.saved('','');}catch(e2){}}})()"
            ui.post {
                try { wv.evaluateJavascript(js, null) } catch (e: Exception) {
                    Log.w(TAG, "blob 내려받기 읽기 실패: ${e.message}")
                }
            }
            return
        }
        if (!u.startsWith("http://") && !u.startsWith("https://")) return
        // http(s) — 앱이 직접 받아 data URL 로 바꾼다 (쿠키 포함 · 로그인 뒤 QR 다운로드)
        val name = entryFileName(contentDisposition, mimetype, u)
        Thread {
            var bytes: ByteArray? = null
            var mime = mimetype ?: ""
            var fname = name
            try {
                val conn = URL(u).openConnection() as HttpURLConnection
                conn.instanceFollowRedirects = true
                conn.connectTimeout = 20000
                conn.readTimeout = 30000
                try { CookieManager.getInstance().getCookie(u)?.let { conn.setRequestProperty("Cookie", it) } } catch (e: Exception) { }
                try { conn.setRequestProperty("User-Agent", webView.settings.userAgentString ?: "Mozilla/5.0") } catch (e: Exception) { }
                val ins: InputStream = conn.inputStream
                val out = ByteArrayOutputStream()
                ins.copyTo(out)
                ins.close()
                bytes = out.toByteArray()
                if (mime.isEmpty()) mime = conn.contentType ?: ""
                if (contentDisposition == null) fname = entryFileName(conn.getHeaderField("Content-Disposition"), mime, u)
            } catch (t: Throwable) {
                Log.w(TAG, "입국서류 내려받기 실패: ${t.message}")
            }
            val data = bytes
            if (data == null || data.isEmpty()) {
                entryDeliverFile("", fname)
                return@Thread
            }
            if (data.size > MAX_ENTRY_FILE_BYTES) {
                ui.post { Toast.makeText(this, "파일이 너무 커서 저장하지 못했어요", Toast.LENGTH_SHORT).show() }
                return@Thread
            }
            val mm = if (mime.isEmpty() || mime.indexOf('/') < 0) "application/octet-stream" else mime
            val b64 = Base64.encodeToString(data, Base64.NO_WRAP)
            entryDeliverFile("data:$mm;base64,$b64", fname)
        }.start()
    }

    /** 내려받기 이름 — Content-Disposition → 주소의 파일명 → 날짜 순으로 짓는다. */
    private fun entryFileName(contentDisposition: String?, mimetype: String?, url: String): String {
        var name = ""
        val cd = contentDisposition ?: ""
        if (cd.isNotEmpty()) {
            val k = cd.indexOf("filename=", ignoreCase = true)
            if (k >= 0) {
                name = cd.substring(k + 9).trim()
                if (name.startsWith("\"")) name = name.drop(1)
                val q = name.indexOf('"')
                if (q >= 0) name = name.substring(0, q)
                val semi = name.indexOf(';')
                if (semi >= 0) name = name.substring(0, semi)
            }
        }
        if (name.isEmpty()) {
            try {
                val path = Uri.parse(url).lastPathSegment ?: ""
                if (path.isNotEmpty() && !path.startsWith("blob")) name = path
            } catch (e: Exception) { }
        }
        if (name.isEmpty()) name = "입국심사 QR " + SimpleDateFormat("MMdd_HHmm", Locale.US).format(Date())
        // 확장자가 없으면 MIME 으로 붙인다 (QR 은 대부분 png)
        if (name.indexOf('.') < 0) {
            val m = (mimetype ?: "").lowercase(Locale.ROOT)
            name += when {
                m.contains("pdf") -> ".pdf"
                m.contains("jpeg") || m.contains("jpg") -> ".jpg"
                m.contains("webp") -> ".webp"
                m.contains("png") -> ".png"
                else -> ".png"
            }
        }
        return name
    }

    /** 받은 파일(또는 화면 캡처)을 페이지 입국심사 서류 칸으로 넘긴다. */
    private fun entryDeliverFile(dataUrl: String, name: String) {
        val d = dataUrl.trim()
        val nm = name.trim()
        if (d.isEmpty()) {
            ui.post { Toast.makeText(this, "저장할 파일을 가져오지 못했어요", Toast.LENGTH_SHORT).show() }
            return
        }
        postEntryFile(d, nm, "🛂 입국심사 서류에 저장했어요")
        // v194: 서류 안에 QR 이 섞여 있으면 QR 만 따로 잘라 한 장 더 보관한다 (원본은 그대로)
        try {
            maybeCropEntryQr(d, nm)
        } catch (t: Throwable) {
            Log.w(TAG, "QR 자동 크롭 예약 실패: ${t.message}")
        }
    }

    /** 페이지의 입국심사 서류 칸(window.jb176EntryFileSaved)에 한 장 넘기고 안내를 띄운다. */
    private fun postEntryFile(dataUrl: String, name: String, toastMsg: String) {
        ui.post {
            try {
                webView.evaluateJavascript(
                    "window.jb176EntryFileSaved&&window.jb176EntryFileSaved(" +
                        JSONObject.quote(dataUrl) + "," + JSONObject.quote(name) + ")",
                    null
                )
                Toast.makeText(this, toastMsg, Toast.LENGTH_SHORT).show()
            } catch (e: Exception) {
                Log.w(TAG, "입국서류 페이지 전달 실패: ${e.message}")
            }
        }
    }

    /* ==== v194 🛂 QR 자동 크롭 ====
       준 요청(2026-12-17): "서류 밑에 큐알이 섞여 있으면 큐알만 따로 뽑아서 큐알칸에 저장은 안되?"
         · 전자입국신고서를 내려받거나 화면을 저장하면 그 안에서 QR 을 찾아(ML Kit Barcode Scanning)
           QR 부분만 정사각형으로 잘라 흰 여백(quiet zone)을 두고 '전자입국신고 QR (자동 크롭)' 한 장을 더 보관한다
         · 원본 서류(QR·PDF·화면)는 그대로 두고 한 장만 더 — 입국심사에서 QR 만 크게 보여 줄 수 있다
         · 사진(jpeg/png/webp)과 PDF(첫 2쪽을 PdfRenderer 로 그림) 모두 본다
         · 그림 전체가 이미 QR 하나뿐이면(바코드 칸이 그림의 65% 이상 · 정사각형) 또 만들지 않는다 */
    private fun maybeCropEntryQr(dataUrl: String, name: String) {
        val d = dataUrl.trim()
        if (!d.startsWith("data:") || !d.contains(";base64,")) return
        if (name.contains("자동 크롭")) return          // 우리가 방금 만든 QR 사본
        Thread {
            val scanner = try {
                BarcodeScanning.getClient(
                    BarcodeScannerOptions.Builder()
                        .setBarcodeFormats(Barcode.FORMAT_QR_CODE)
                        .build()
                )
            } catch (t: Throwable) {
                Log.w(TAG, "QR 스캐너를 열지 못했어요: ${t.message}")
                return@Thread
            }
            try {
                val comma = d.indexOf(',')
                val head = d.substring(0, comma)
                val bytes = Base64.decode(d.substring(comma + 1), Base64.DEFAULT)
                if (bytes.size < 64) return@Thread
                val isPdf = head.contains("pdf", ignoreCase = true) ||
                    (bytes.size > 4 && bytes[0] == 0x25.toByte() && bytes[1] == 0x50.toByte() &&
                        bytes[2] == 0x44.toByte() && bytes[3] == 0x46.toByte())
                val pages: List<Bitmap> = if (isPdf) {
                    renderPdfPages(bytes, 2)
                } else {
                    val bmp = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                    if (bmp != null) listOf(bmp) else emptyList()
                }
                if (pages.isEmpty()) return@Thread
                for (bmp in pages) {
                    val codes = try {
                        Tasks.await(scanner.process(InputImage.fromBitmap(bmp, 0)), 15, TimeUnit.SECONDS)
                    } catch (t: Throwable) {
                        Log.w(TAG, "QR 을 읽지 못했어요: ${t.message}")
                        null
                    }
                    if (codes == null || codes.isEmpty()) continue
                    var box: Rect? = null
                    for (c in codes) {
                        val bb = c.boundingBox
                        if (bb != null && bb.width() > 0 && bb.height() > 0) { box = bb; break }
                    }
                    val b = box ?: continue
                    if (!qrNeedsCrop(bmp, b)) continue
                    val crop = qrSquareCrop(bmp, b) ?: continue
                    val out = ByteArrayOutputStream()
                    crop.compress(Bitmap.CompressFormat.PNG, 100, out)
                    try { crop.recycle() } catch (e: Exception) { }
                    val b64 = Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP)
                    val qrName = "전자입국신고 QR (자동 크롭) " +
                        SimpleDateFormat("MMdd_HHmm", Locale.US).format(Date()) + ".png"
                    postEntryFile("data:image/png;base64,$b64", qrName, getString(R.string.entry_qr_cropped))
                    Log.i(TAG, "v194: QR 자동 크롭 저장 (${b.width()}x${b.height()})")
                    break
                }
            } catch (t: Throwable) {
                Log.w(TAG, "QR 자동 크롭 실패: ${t.message}")
            } finally {
                try { scanner.close() } catch (e: Exception) { }
            }
        }.start()
    }

    /** 그림 전체가 이미 QR 하나뿐이면(칸이 65% 이상 · 거의 정사각형) 잘라 낼 필요가 없다. */
    private fun qrNeedsCrop(src: Bitmap, box: Rect): Boolean {
        val w = src.width
        val h = src.height
        if (w <= 0 || h <= 0) return false
        val bw = kotlin.math.abs(box.width())
        val bh = kotlin.math.abs(box.height())
        if (bw <= 0 || bh <= 0) return false
        val cover = (bw.toLong() * bh.toLong()).toDouble() / (w.toLong() * h.toLong()).toDouble()
        val ratio = if (w > h) w.toFloat() / h.toFloat() else h.toFloat() / w.toFloat()
        return !(cover >= 0.65 && ratio < 1.45f)
    }

    /** QR 상자 둘레를 조금 남겨(조용한 여백) 정사각형으로 자른다 — 그림 밖으로 나가면 흰 바탕을 덧댄다. */
    private fun qrSquareCrop(src: Bitmap, box: Rect): Bitmap? {
        val bw = src.width
        val bh = src.height
        if (bw <= 0 || bh <= 0) return null
        var l = box.left
        var t = box.top
        var r = box.right
        var b = box.bottom
        if (r < l) { val x = l; l = r; r = x }
        if (b < t) { val y = t; t = b; b = y }
        if (r <= l || b <= t) return null
        // 조용한 여백(quiet zone) — QR 한 변의 12% (최소 10px · 최대 60px)
        val side0 = maxOf(r - l, b - t)
        val pad = (side0 * 0.12f).toInt().coerceIn(10, 60)
        val cl = (l - pad).coerceIn(0, bw - 1)
        val ct = (t - pad).coerceIn(0, bh - 1)
        val cr = (r + pad).coerceIn(cl + 1, bw)
        val cb = (b + pad).coerceIn(ct + 1, bh)
        val cw = cr - cl
        val ch = cb - ct
        val outSide = maxOf(cw, ch).coerceAtLeast(32)
        val out = Bitmap.createBitmap(outSide, outSide, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(out)
        canvas.drawColor(Color.WHITE)
        val dx = (outSide - cw) / 2
        val dy = (outSide - ch) / 2
        canvas.drawBitmap(src, Rect(cl, ct, cr, cb), Rect(dx, dy, dx + cw, dy + ch), Paint(Paint.FILTER_BITMAP_FLAG))
        return out
    }

    /** PDF 첫 쪽들을 QR 을 찾을 만큼만 그림으로 만든다 (긴 쪽 1600px). */
    private fun renderPdfPages(bytes: ByteArray, maxPages: Int): List<Bitmap> {
        val out = ArrayList<Bitmap>()
        var pfd: ParcelFileDescriptor? = null
        var renderer: PdfRenderer? = null
        var tmp: File? = null
        try {
            tmp = File(cacheDir, "entry_qr_scan.pdf")
            FileOutputStream(tmp).use { it.write(bytes) }
            pfd = ParcelFileDescriptor.open(tmp, ParcelFileDescriptor.MODE_READ_ONLY)
            renderer = PdfRenderer(pfd)
            val n = minOf(renderer.pageCount, maxPages.coerceAtLeast(1))
            for (i in 0 until n) {
                var page: PdfRenderer.Page? = null
                try {
                    page = renderer.openPage(i)
                    val w = page.width.coerceAtLeast(1)
                    val h = page.height.coerceAtLeast(1)
                    val scale = 1600f / maxOf(w, h).toFloat()
                    val pw = (w * scale).toInt().coerceAtLeast(1)
                    val ph = (h * scale).toInt().coerceAtLeast(1)
                    val bmp = Bitmap.createBitmap(pw, ph, Bitmap.Config.ARGB_8888)
                    bmp.eraseColor(Color.WHITE)
                    page.render(bmp, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                    out.add(bmp)
                } catch (t: Throwable) {
                    Log.w(TAG, "PDF 쪽을 그리지 못했어요: ${t.message}")
                } finally {
                    try { page?.close() } catch (e: Exception) { }
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "PDF 를 열지 못했어요: ${t.message}")
        } finally {
            try { renderer?.close() } catch (e: Exception) { }
            try { pfd?.close() } catch (e: Exception) { }
            try { tmp?.delete() } catch (e: Exception) { }
        }
        return out
    }

    /** blob: 을 페이지 JS 가 읽어 data URL 로 돌려줄 때 쓰는 다리. */
    inner class EntryBridge {
        @JavascriptInterface
        fun saved(dataUrl: String?, name: String?) {
            entryDeliverFile(dataUrl ?: "", name ?: "")
        }
    }

    /**
     * v198: 이어폰 마이크를 실제로 쓸 수 있는 상태인가 — 이어폰 우선 켜짐 + 블루투스 켜짐 + 연결된 통신 장치 있음.
     *   이 조건이 아닐 때는 오디오 포커스(USAGE_VOICE_COMMUNICATION)도, MODE_IN_COMMUNICATION 도 걸지 않는다.
     */
    private fun canUseBluetoothMic(): Boolean {
        /* v323 🎧 자동 모드 + 이어폰 = 폰 마이크 + 순수 A2DP 스테레오 — autoStereoNoSco 가 최우선 (주머니 모드라도 자동 모드에선 SCO/HFP 금지) */
        if (autoStereoNoSco) { btColdStart = false; return false }
        if (!btPreferred || !bluetoothEnabled()) return false
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
        return hasBluetoothCommDevice(am)
    }

    /** v198: 지금 연결된 블루투스 통신 장치(SCO·BLE 헤드셋)가 있는가 */
    private fun hasBluetoothCommDevice(am: AudioManager): Boolean {
        return try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                if (checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) !=
                    PackageManager.PERMISSION_GRANTED
                ) return false
                am.availableCommunicationDevices.any {
                    it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                        it.type == AudioDeviceInfo.TYPE_BLE_HEADSET
                }
            } else {
                val mgr = getSystemService(Context.BLUETOOTH_SERVICE) as? android.bluetooth.BluetoothManager
                val adapter = mgr?.adapter ?: return false
                @Suppress("DEPRECATION")
                adapter.getProfileConnectionState(android.bluetooth.BluetoothProfile.HEADSET) ==
                    android.bluetooth.BluetoothAdapter.STATE_CONNECTED
            }
        } catch (e: Exception) {
            false
        }
    }

    /**
     * v135: 이어폰 마이크는 '듣는 동안'에만 켠다 — 듣기를 시작할 때(beginListen) 부른다.
     *  · 이어폰 우선(btPreferred)이 꺼져 있거나, 블루투스가 꺼져 있거나, 이어폰이 없으면 아무것도 하지 않는다
     *    (그때는 폰 마이크로 듣는다 — 라우팅을 걸지 않으므로 이어폰 음악도 그대로 난다).
     *  · API 31+ : MODE_IN_COMMUNICATION + setCommunicationDevice(이어폰)
     *  · API <31 : startBluetoothSco + isBluetoothScoOn + MODE_IN_COMMUNICATION
     *  · 이미 켜져 있으면(자동 대화·AI 음성 대화: btKeepSession) 그대로 둔다.
     *  · v143: btSessionActive 가 true 여도 실제 통신 장치가 이어폰인지 다시 본다 — 풀렸으면 다시 잡는다.
     *  · 이번에 새로 켰으면(cold start) btColdStart = true — beginListen 이 SCO 링크를 기다린 뒤 듣기를 건다.
     * WhisperSpeech 는 bluetoothMic 를 보고 AudioRecord 소스를 VOICE_COMMUNICATION 으로 바꾸고
     * 이어폰 입력 장치를 setPreferredDevice 로 직접 지정한다.
     * 돌려주는 값: 이번에 이어폰 마이크로 듣는지 (SCO 링크가 열릴 때까지 조금 기다리는 데 쓴다).
     */
    /** v230: 이어폰 모드 — 지금 블루투스 이어폰이 붙어 있는지 (입력 장치 또는 통신 장치 기준) */
    private fun isBluetoothHeadsetConnected(): Boolean {
        if (!bluetoothEnabled()) return false
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
        try {
            if (hasBluetoothCommDevice(am)) return true
            val ins = am.getDevices(AudioManager.GET_DEVICES_INPUTS)
            return ins.any {
                it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                    (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
                        it.type == AudioDeviceInfo.TYPE_BLE_HEADSET)
            }
        } catch (e: Exception) {
            return false
        }
    }

    private fun acquireBluetoothMic(): Boolean {
        btColdStart = false
        /* v323 🎧 자동 모드 = SCO 완전 차단 — autoStereoNoSco 가 최우선 (잔존 earphoneMode·earphoneBtMicTest 플래그라도 즉시 탈출) */
        if (autoStereoNoSco) {
            WhisperSpeech.bluetoothMic = false
            try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }
            /* v325: 이미 SCO 통화 라우팅이 없으면 굳이 clearCommunicationDevice·stopBluetoothSco·MODE_NORMAL 을 부르지 않는다
               (v323 은 매 beginListen 마다 force 해제 — 턴마다 오디오 라우트를 건드려 다음 턴 인식이 흔들릴 수 있었다) */
            try {
                val am0 = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
                if (btSessionActive || (am0 != null && (isBluetoothCommOpen(am0) || am0.mode == AudioManager.MODE_IN_COMMUNICATION))) {
                    releaseBluetoothMic(force = true)
                }
            } catch (t: Throwable) { }
            return false
        }
        /* ==== v239 🎧 이어폰 마이크로 듣기 (테스트 · 기본 OFF) ====
           이어폰 모드에서 토글을 켰을 때만 v232~v234 의 SCO 경로를 그대로 되살린다 (주머니 모드 — 폰 본체 마이크가 먹먹할 때).
           그 밖(수동·🔒 켜놓기·자동 대화·이어폰 모드 기본)은 아래 v235 규칙 그대로 폰 본체 마이크로만 듣는다. */
        if (earphoneMode && earphoneBtMicTest) {
            val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
            if (am == null) return false
            /* v241: 방금 SCO 가 무음이라 자동 폴백된 직후(SCO_FALLBACK_MS)에는 폰 본체 마이크로 듣는다 (코드 S2) */
            if (scoBlockedNow()) {
                if (!earphoneBtOnly) {
                    WhisperSpeech.bluetoothMic = false
                    try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }
                    try { releaseBluetoothMic(force = true) } catch (t: Throwable) { }
                    return false
                }
                /* v245 📵 이어폰 마이크만 사용 — 방금 폰 마이크로 폴백된 기록이 있어도 SCO 를 다시 연다 (폰 마이크로는 안 간다) */
                scoBlockedUntil = 0L
            }
            if (!bluetoothEnabled()) {                 // 폰 블루투스가 꺼져 있으면 이어폰이 없다
                WhisperSpeech.bluetoothMic = false
                return false
            }
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    if (checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED) {
                        WhisperSpeech.bluetoothMic = false
                        /* v246 🎧 권한이 없으면 조용히 S1 이 되지 않게 — UI 스레드에서 한 번 물어보고, 화면에는 S0(블루투스 권한이 필요해요)를 알린다 */
                        askBtConnectPermission()
                        return false
                    }
                    // v143: btSessionActive 가 true 여도 실제 통신 장치가 아직/지금 이어폰인지 다시 본다
                    if (btSessionActive && WhisperSpeech.bluetoothMic && isBluetoothCommOpen(am)) {
                        Log.i(TAG, "이어폰 마이크 이미 열려 있음 → 대기 없이 듣기")
                        try { deepgramSpeech?.setEarphoneBtMic(true) } catch (t: Throwable) { }
                        return true                   // 이미 붙어 있다 — 기다리지 않고 바로 듣는다
                    }
                    /* v247 🎧 통신 장치(communicationDevice)가 null 로 읽히는 기기에서도, 턴 사이에 유지 중인 SCO(btSessionActive +
                       WhisperSpeech.bluetoothMic = v244 earphoneBtMic 플래그)가 있으면 이미 열린 것으로 본다 → 대기 없이 듣는다.
                       v248 🐛 v247 은 여기서 setCommunicationDevice 를 아예 건너뛰어, 시스템이 SCO 를 살짝 놓친 뒤로는 다시 열지 못하고
                       0프레임(「— (소리가 안 들어와요)」)으로 멈췄다 — 유지 중이어도 라우팅을 한 번 더 멱등하게 밀어 준다 (끊지 않고 재지정) */
                    if (btSessionActive && WhisperSpeech.bluetoothMic && earScoKeep() && communicationDeviceNull(am)) {
                        val commDevs2 = try { am.availableCommunicationDevices } catch (t: Throwable) { null }
                        val dev2 = commDevs2?.firstOrNull { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO }
                            ?: commDevs2?.firstOrNull { it.type == AudioDeviceInfo.TYPE_BLE_HEADSET }
                        if (dev2 != null) {
                            try {
                                amTrack("acquireBtMic", "m3")
                                am.mode = AudioManager.MODE_IN_COMMUNICATION
                                kickBluetoothSco(am)
                                amTrack("acquireBtMic", "devSet")
                                am.setCommunicationDevice(dev2)
                            } catch (t: Throwable) { }
                        }
                        Log.i(TAG, "v248 이어폰 마이크 유지 중(통신 장치 null) — 라우팅 다시 밀어 줌: ${dev2?.productName}")
                        try { deepgramSpeech?.setEarphoneBtMic(true) } catch (t: Throwable) { }
                        return true
                    }
                    /* v241: SCO 를 먼저 고른다 — BLE_HEADSET(LE Audio)이 함께 보여도 실제 통화 라우팅은 SCO 로 열리는 이어폰이 많다 */
                    val commDevs = am.availableCommunicationDevices
                    val dev = commDevs.firstOrNull { it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO }
                        ?: commDevs.firstOrNull { it.type == AudioDeviceInfo.TYPE_BLE_HEADSET }
                    if (dev == null) {                 // 연결된 이어폰이 없다 → 폰 본체 마이크로
                        WhisperSpeech.bluetoothMic = false
                        btSessionActive = false
                        /* v245 📵 이어폰 마이크만 사용 — 이어폰이 없다고 폰 마이크로 몰래 듣지 않는다 · 이유(S1)를 화면에 알린다 */
                        if (earphoneBtOnly) { try { emit("micStatus", "code" to "S1") } catch (t: Throwable) { } }
                        return false
                    }
                    amTrack("acquireBtMic", "m3")
                    am.mode = AudioManager.MODE_IN_COMMUNICATION
                    /* v245: 일부 기기는 setCommunicationDevice 만으로 SCO 링크가 안 열려 startBluetoothSco() 로 한 번 밀어 준다 (실패 무시) */
                    kickBluetoothSco(am)
                    amTrack("acquireBtMic", "devSet")
                    val ok = am.setCommunicationDevice(dev)
                    btSessionActive = ok
                    WhisperSpeech.bluetoothMic = ok
                    try { deepgramSpeech?.setEarphoneBtMic(ok) } catch (t: Throwable) { }
                    btColdStart = ok                 // v143: 이번에 새로 켰으면 SCO 링크를 기다린다
                    if (!ok) {
                        /* v245 🎧 첫 호출이 false 여도 곧바로 한 번 더 시도한다 (startBluetoothSco kick + setCommunicationDevice 재시도) —
                           어떤 기기는 첫 setCommunicationDevice 가 false 를 주고 바로 다음 호출에 성공한다 */
                        val okRetry = try {
                            kickBluetoothSco(am)
                            amTrack("acquireBtMic", "m3retry")
                            am.mode = AudioManager.MODE_IN_COMMUNICATION
                            am.setCommunicationDevice(dev)
                        } catch (t: Throwable) { false }
                        if (okRetry) {
                            btSessionActive = true
                            WhisperSpeech.bluetoothMic = true
                            try { deepgramSpeech?.setEarphoneBtMic(true) } catch (t: Throwable) { }
                            btColdStart = true
                            Log.i(TAG, "v245 이어폰 마이크 켬(테스트·재시도 성공): ${dev.productName}")
                            return true
                        }
                        // v241: 라우팅 실패(코드 S1)
                        amTrack("acquireBtMic", "m0")
                        try { am.mode = AudioManager.MODE_NORMAL } catch (t: Throwable) { }
                        Log.w(TAG, "이어폰 마이크 켜기 실패(코드 S1): ${dev.productName} set=false")
                        /* v245 📵 이어폰 마이크만 사용 — 라우팅 실패(S1)를 화면에 알린다 (DeepgramSpeech 도 폰 마이크로 듣지 않는다) */
                        if (earphoneBtOnly) { try { emit("micStatus", "code" to "S1") } catch (t: Throwable) { } }
                        return false
                    }
                    Log.i(TAG, "이어폰 마이크 켬(테스트): ${dev.productName} set=$ok")
                    return ok
                }
                // API <31: startBluetoothSco 경로
                @Suppress("DEPRECATION")
                val scoOn = am.isBluetoothScoOn
                if (btSessionActive && WhisperSpeech.bluetoothMic && (scoOn || earScoKeep())) {
                    Log.i(TAG, "이어폰 마이크 이미 열려 있음(SCO) → 대기 없이 듣기")
                    try { deepgramSpeech?.setEarphoneBtMic(true) } catch (t: Throwable) { }
                    return true
                }
                amTrack("acquireBtMic", "scoOn")
                @Suppress("DEPRECATION")
                am.isBluetoothScoOn = true
                @Suppress("DEPRECATION")
                am.startBluetoothSco()
                amTrack("acquireBtMic", "m3")
                am.mode = AudioManager.MODE_IN_COMMUNICATION
                btSessionActive = true
                WhisperSpeech.bluetoothMic = true
                btColdStart = true                     // 새로 켰다 — SCO 링크를 기다린다
                try { deepgramSpeech?.setEarphoneBtMic(true) } catch (t: Throwable) { }
                Log.i(TAG, "이어폰 마이크 켬 (SCO · 테스트)")
                return true
            } catch (e: Exception) {
                WhisperSpeech.bluetoothMic = false
                Log.w(TAG, "이어폰 마이크 켜기 실패: ${e.message}")
                /* v246 📵 이어폰 마이크만 사용 — 예외로 실패해도 라우팅 실패(S1)를 화면에 알린다 */
                if (earphoneBtOnly) { try { emit("micStatus", "code" to "S1") } catch (t: Throwable) { } }
                return false
            }
        }
        /* ==== v235: 블루투스 이어폰 마이크(SCO)는 이제 어떤 모드에서도 쓰지 않는다 ====
           준 제보(2026-12-19): "블루투스가 켜져 있으면 자동 모드와 수동 모드가 잘 안 돼.
                              수동 모드, 자동 모드 상태에서는 블루투스(마이크 SCO)가 자동으로 꺼져야 할 것 같아"
             · 수동 마이크(micBtn·micBtn2) · 🔒 켜놓기 · 자동 대화 모드 · 이어폰 모드 — 모두 폰 본체 마이크로만 듣는다
             · 이어폰이 붙어 있어도 SCO 핸드셰이크(1초 지연) · 통화 음질 · 오인식이 없고, 이어폰은 A2DP 로 소리만 낸다
             · 남아 있던 SCO 라우팅은 부를 때마다 즉시 푼다 (다른 앱·이전 세션이 잡아 둔 것까지) */
        WhisperSpeech.bluetoothMic = false
        try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }
        try { releaseBluetoothMic(force = true) } catch (t: Throwable) { }
        return false
    }

    private fun scoBlockedNow(): Boolean = scoBlockedUntil > SystemClock.uptimeMillis()

    /** v246 🎧 블루투스 "근처 기기"(BLUETOOTH_CONNECT) 권한 요청 — 이어폰 마이크(SCO)를 여는 데 필요하다
     *  · 이어폰 루프(400ms 재시도)가 부를 때마다 권한 창을 띄우지 않게 BT_PERM_ASK_GAP_MS 마다 한 번만 묻는다
     *  · 화면에는 micStatus "S0"(= 블루투스 "근처 기기" 권한을 허용해 주세요)를 보낸다 · 결과는 onRequestPermissionsResult(REQ_BT) 가 알린다 */
    private fun askBtConnectPermission() {
        try {
            val now = SystemClock.uptimeMillis()
            if (btPermAskedAt > 0L && (now - btPermAskedAt) < BT_PERM_ASK_GAP_MS) return
            btPermAskedAt = now
            try { emit("micStatus", "code" to "S0") } catch (t: Throwable) { }
            ui.post {
                try {
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
                        checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED
                    ) {
                        requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), REQ_BT)
                    }
                } catch (t: Throwable) { }
            }
        } catch (t: Throwable) { }
    }

    /** v245 🎧 startBluetoothSco() kick — 일부 기기에서 setCommunicationDevice 만으로는 SCO 링크가 안 열려 한 번 밀어 준다 (deprecated · 실패는 무시)
     *  해제는 releaseBluetoothMic 이 stopBluetoothSco() + isBluetoothScoOn=false 로 한다 */
    @Suppress("DEPRECATION")
    private fun kickBluetoothSco(am: AudioManager) {
        /* v330: 자동 모드(noSco1)에서는 SCO 시작 요청 자체를 막는다 */
        if (autoStereoNoSco) { amTrack("kickBtSco", "blocked"); return }
        amTrack("kickBtSco", "scoOn")
        try { am.startBluetoothSco() } catch (t: Throwable) { }
    }

    /**
     * v143: 지금 오디오가 이어폰 통화(SCO·BLE) 링크로 열려 있는지.
     *  · API 31+ : communicationDevice 가 이어폰인지
     *  · API <31 : isBluetoothScoOn
     */
    private fun isBluetoothCommOpen(am: AudioManager): Boolean = try {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            val cur = am.communicationDevice
            cur != null && (cur.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
                cur.type == AudioDeviceInfo.TYPE_BLE_HEADSET)
        } else {
            @Suppress("DEPRECATION")
            am.isBluetoothScoOn
        }
    } catch (e: Exception) {
        false
    }

    /**
     * v143: 방금 켠 이어폰 통화(SCO) 링크가 실제로 붙을 때까지 50ms 간격으로 기다린다.
     *   수동 모드에서 '듣는 중'을 켜는 순간 마이크가 100% 열려 있어 앞 단어가 잘리지 않는다.
     *   돌려주는 값: 붙었는지 (시간이 다 되면 false — 그래도 듣기는 시작한다).
     */
    private fun waitForBluetoothCommLink(maxMs: Long): Boolean {
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
        var waited = 0L
        while (waited <= maxMs) {
            if (isBluetoothCommOpen(am)) {
                Log.i(TAG, "이어폰 통화 링크 열림 (${waited}ms 기다림)")
                return true
            }
            try {
                Thread.sleep(BT_SCO_POLL_MS)
            } catch (e: InterruptedException) {
                return false
            }
            waited += BT_SCO_POLL_MS
        }
        Log.w(TAG, "이어폰 통화 링크 ${maxMs}ms 안에 안 열림 — 그래도 듣기 시작")
        return isBluetoothCommOpen(am)
    }

    /** v247 🎧 이어폰 모드 + 이어폰 마이크로 듣기(테스트) — SCO 세션을 듣기 턴 사이에도 유지할지
     *   · 턴마다 onEnd → releaseBluetoothMic() 가 SCO 를 풀어 버려, 다음 턴에 setCommunicationDevice 를 새로 잡다가
     *     성공(실제 소리)과 실패(S1 · -90 dB)가 번갈아 나던 문제 → 이 모드에서는 btKeepSession 처럼 턴 사이에 유지한다
     *   · SCO 가 막힌 상태(scoBlockedNow) 이거나 블루투스가 꺼졌으면 유지하지 않는다 (다음 턴에 다시 잡는다) */
    private fun earScoKeep(): Boolean {
        /* v323 🎧 자동 모드(autoStereoNoSco)가 최우선 — 잔존 earphoneMode·earphoneBtMicTest 플래그가 있어도 SCO 를 유지하지 않는다 */
        if (autoStereoNoSco) return false
        return try {
            earphoneMode && earphoneBtMicTest && !scoBlockedNow() && bluetoothEnabled()
        } catch (t: Throwable) { false }
    }

    /** v247 🎧 API 31+ 에서 communicationDevice 가 null 로 읽히는 기기인지 (이 기기에서도 SCO 가 열려 있을 때 null 이 나온다) */
    private fun communicationDeviceNull(am: AudioManager): Boolean = try {
        Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && am.communicationDevice == null
    } catch (t: Throwable) { false }

    /**
     * v135: 듣기가 끝나면 곧바로 이어폰 통화(SCO) 라우팅을 풀고 MODE_NORMAL 로 되돌린다 —
     * 이어폰이 다시 A2DP 로 돌아가 음악이 이어서 나온다.
     *  · force=false 이고 btKeepSession(자동 대화·AI 음성 대화)이면 그대로 유지한다 (턴마다 끊었다 켜지 않게).
     *  · v247: earphoneMode + earphoneBtMicTest(이어폰 마이크로 듣기) 도 턴 사이에 유지한다 (earScoKeep).
     *  · force=true 는 onPause·onDestroy·이어폰 우선 끄기처럼 반드시 풀어야 하는 자리에서 쓴다.
     */
    private fun releaseBluetoothMic(force: Boolean = false) {
        /* v247 🎧 이어폰 모드 + 이어폰 마이크로 듣기 — 턴 사이에 SCO 세션을 유지한다
           · 끄는 자리는 반드시 force=true — setEarphoneMode(false) · setEarphoneBtMic(false) · onScoSilent(폰 폴백) ·
             pauseEarphoneForCall · scoBlockedNow · onPause(일반 모드) · onDestroy */
        if (!force && (btKeepSession || earScoKeep())) {
            if (!btKeepSession) Log.i(TAG, "v247 이어폰 마이크(SCO) 세션 유지 — 턴 사이에 끊지 않는다")
            return
        }
        WhisperSpeech.bluetoothMic = false
        try { deepgramSpeech?.setEarphoneBtMic(false) } catch (t: Throwable) { }
        // v148: 수동 모드는 포커스를 잡지 않으므로 여기서 반납할 것도 없다
        //   (상시 포커스는 btKeepSession 이 끝날 때 setBluetoothKeep(false) 가 반납한다)
        if (!btSessionActive && !force) return
        btSessionActive = false
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return
        try {
            amTrack("releaseBluetoothMic", "devClr")
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                am.clearCommunicationDevice()
            }
            // v232: Android 12+ 에서도 stopBluetoothSco() 를 한 번 더 불러 SCO 링크를 확실히 끊는다
            amTrack("releaseBluetoothMic", "scoOff")
            @Suppress("DEPRECATION")
            try { am.stopBluetoothSco() } catch (t: Throwable) { }
            @Suppress("DEPRECATION")
            try { am.isBluetoothScoOn = false } catch (t: Throwable) { }
            amTrack("releaseBluetoothMic", "m0")
            am.mode = AudioManager.MODE_NORMAL
            Log.i(TAG, "이어폰 마이크 끔 → 일반 모드 (음악 재생)")
        } catch (e: Exception) {
            Log.w(TAG, "이어폰 마이크 끄기 실패: ${e.message}")
        }
    }

    /**
     * v135: 오디오 포커스 — 자동 대화·AI 음성 대화에서는 다른 앱 음악을 확실히 멈춘다.
     *  · v148: 수동 번역(듣기·읽어 주기)은 포커스를 아예 잡지 않는다 — 이어폰 음악이 계속 나온다
     *          (준 요청 2026-12-16: "번역되는 동안에도 음악이 계속 나와도 될 거 같아").
     *  · AUDIOFOCUS_GAIN : 자동 대화·AI 음성 대화. 대화가 끝날 때까지 갖고 있는다 (음악 공존 없음).
     */
    private fun requestAudioFocus(kind: Int = 2): Boolean {
        // 이미 같은 종류의 포커스를 갖고 있으면 다시 요청하지 않는다
        if (focusHeld && focusKind == kind) return true
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
        val gain = AudioManager.AUDIOFOCUS_GAIN
        /* v334 🎧 kind 3(자동 대화 + 이어폰 MediaSession)은 USAGE_MEDIA 로 잡는다 —
           USAGE_VOICE_COMMUNICATION 포커스는 삼성 OneUI 에서 블루투스 SCO(통화) 라우팅을 되살려,
           noSco1(자동 모드 · A2DP) 인데도 commDev=7 · sco1 이 다시 켜지고(자동 감시가 꺼도 곧바로 되살아남)
           그 사이 폰 마이크 AudioRecord 가 흔들려 말 중간이 잘렸다 (v333 영상 f_02/f_03 · cut=timer ko 2508ms).
           kind 2(핸즈프리 주머니 모드 = SCO 마이크)만 USAGE_VOICE_COMMUNICATION 을 유지한다. */
        val isMediaFocus = (kind == 3)
        val ok = try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                val req = AudioFocusRequest.Builder(gain)
                    .setAudioAttributes(
                        AudioAttributes.Builder()
                            .setUsage(if (isMediaFocus) AudioAttributes.USAGE_MEDIA else AudioAttributes.USAGE_VOICE_COMMUNICATION)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                            .build()
                    )
                    .setWillPauseWhenDucked(true)
                    .setOnAudioFocusChangeListener(focusListener)
                    .build()
                focusRequest = req
                am.requestAudioFocus(req) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED
            } else {
                @Suppress("DEPRECATION")
                am.requestAudioFocus(focusListener, if (isMediaFocus) AudioManager.STREAM_MUSIC else AudioManager.STREAM_VOICE_CALL, gain) ==
                    AudioManager.AUDIOFOCUS_REQUEST_GRANTED
            }
        } catch (e: Exception) {
            Log.w(TAG, "오디오 포커스 요청 실패: ${e.message}")
            false
        }
        focusHeld = ok
        focusKind = if (ok) kind else 0
        Log.i(TAG, "오디오 포커스 GAIN ok=$ok kind=$kind")
        return ok
    }

    /**
     * v148: 덕킹 포커스 — 여행 비서 AI 설명을 읽어 주는 동안만 배경 음악을 '살짝 숙인다'.
     *  · AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK 이라 다른 앱은 멈추지 않고 음량만 낮춘다.
     *  · 읽기가 끝나면(onDone/onError/stopSpeaking) 바로 돌려준다.
     */
    private fun requestDuckFocus(): Boolean {
        if (duckHeld) return true
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager ?: return false
        val gain = AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK
        val ok = try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                val req = AudioFocusRequest.Builder(gain)
                    .setAudioAttributes(
                        AudioAttributes.Builder()
                            .setUsage(AudioAttributes.USAGE_MEDIA)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                            .build()
                    )
                    .setOnAudioFocusChangeListener(focusListener)
                    .build()
                duckRequest = req
                am.requestAudioFocus(req) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED
            } else {
                @Suppress("DEPRECATION")
                am.requestAudioFocus(focusListener, AudioManager.STREAM_MUSIC, gain) ==
                    AudioManager.AUDIOFOCUS_REQUEST_GRANTED
            }
        } catch (e: Exception) {
            Log.w(TAG, "덕킹 포커스 요청 실패: ${e.message}")
            false
        }
        duckHeld = ok
        Log.i(TAG, "오디오 포커스 DUCK ok=$ok")
        return ok
    }

    /** v148: 덕킹 포커스를 돌려준다 — 배경 음악이 원래 음량으로 돌아온다. */
    private fun abandonDuckFocus() {
        if (!duckHeld) return
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
        if (am != null) {
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    val req = duckRequest
                    if (req != null) am.abandonAudioFocusRequest(req)
                } else {
                    @Suppress("DEPRECATION")
                    am.abandonAudioFocus(focusListener)
                }
            } catch (e: Exception) {
                Log.w(TAG, "덕킹 포커스 반납 실패: ${e.message}")
            }
        }
        duckRequest = null
        duckHeld = false
        Log.i(TAG, "덕킹 포커스 반납 → 음악 음량 복귀")
    }

    /** 포커스를 돌려준다 — 다른 앱의 음악이 다시 재생된다.
     *  · v330: kind 3(자동+이어폰 MediaSession) 포커스는 stopAutoMediaSession(kindOnly = 3) 이나 force = true 만 반납한다
     *    — setBluetoothKeep(false) 가 같은 순간 불려도 이어폰 버튼용 포커스를 뺏지 않게. */
    private fun abandonAudioFocus(force: Boolean = false, kindOnly: Int = 0) {
        if (!focusHeld) {
            focusKind = 0
            return
        }
        if (kindOnly != 0 && focusKind != kindOnly) return
        if (!force && kindOnly == 0 && focusKind == 3) return
        val am = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
        if (am != null) {
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    val req = focusRequest
                    if (req != null) am.abandonAudioFocusRequest(req)
                } else {
                    @Suppress("DEPRECATION")
                    am.abandonAudioFocus(focusListener)
                }
            } catch (e: Exception) {
                Log.w(TAG, "오디오 포커스 반납 실패: ${e.message}")
            }
        }
        focusRequest = null
        focusHeld = false
        focusKind = 0
        Log.i(TAG, "오디오 포커스 반납 → 음악 재생 재개")
    }

    // =====================================================================
    //  사진 글자 인식 (ML Kit Text Recognition)
    // =====================================================================

    private val ocrClients = HashMap<String, TextRecognizer>()

    private fun ocrRecognizer(langHint: String): TextRecognizer {
        val key = ocrKey(langHint)
        synchronized(ocrClients) {
            ocrClients[key]?.let { return it }
            val client = when (key) {
                "ko" -> TextRecognition.getClient(KoreanTextRecognizerOptions.Builder().build())
                "ja" -> TextRecognition.getClient(JapaneseTextRecognizerOptions.Builder().build())
                "zh" -> TextRecognition.getClient(ChineseTextRecognizerOptions.Builder().build())
                else -> TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
            }
            ocrClients[key] = client
            return client
        }
    }

    /** 언어별 인식기를 한 번만 만들어 두고 계속 쓴다 (사진마다 새로 만들던 것을 재사용). */
    private fun ocrKey(langHint: String): String {
        val h = langHint.lowercase(Locale.ROOT)
        return when {
            h.startsWith("ko") -> "ko"
            h.startsWith("ja") -> "ja"
            h.startsWith("zh") || h.startsWith("cn") -> "zh"
            else -> "lat"
        }
    }

    /** 화면이 닫힐 때 인식기를 정리한다. */
    private fun closeOcrClients() {
        synchronized(ocrClients) {
            for (c in ocrClients.values) {
                try {
                    c.close()
                } catch (e: Exception) {
                    // 무시
                }
            }
            ocrClients.clear()
        }
    }

    /** data URL(base64) 사진을 읽어 줄 단위 글자 + 좌표(x,y,w,h) 를 JSON 으로 돌려준다. */
    private fun runOcr(dataUrl: String, langHint: String, reqId: String) {
        val b64 = if (dataUrl.contains("base64,")) dataUrl.substringAfter("base64,") else dataUrl
        val bitmap: Bitmap? = try {
            val bytes = Base64.decode(b64, Base64.DEFAULT)
            BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
        } catch (e: Exception) {
            Log.w(TAG, "OCR 이미지 디코드 실패: ${e.message}")
            null
        }
        if (bitmap == null) {
            emit("ocr", "reqId" to reqId, "error" to "decode")
            return
        }
        val recognizer = ocrRecognizer(langHint)
        val image = InputImage.fromBitmap(bitmap, 0)
        recognizer.process(image)
            .addOnSuccessListener { vision ->
                try {
                    val arr = JSONArray()
                    for (block in vision.textBlocks) {
                        for (line in block.lines) {
                            val text = line.text?.trim() ?: continue
                            if (text.isEmpty()) continue
                            val r = line.boundingBox ?: continue
                            val o = JSONObject()
                            o.put("text", text)
                            o.put("x", r.left)
                            o.put("y", r.top)
                            o.put("w", r.width())
                            o.put("h", r.height())
                            arr.put(o)
                            // 한 페이지를 다 담도록 넉넉히 (예전 80줄 제한에서는 아래·옆 단이 잘렸다)
                            if (arr.length() >= 400) break
                        }
                        if (arr.length() >= 400) break
                    }
                    val out = JSONObject()
                    out.put("imgW", bitmap.width)
                    out.put("imgH", bitmap.height)
                    out.put("blocks", arr)
                    emit("ocr", "reqId" to reqId, "json" to out.toString())
                } catch (e: Exception) {
                    emit("ocr", "reqId" to reqId, "error" to (e.message ?: "ocr_json"))
                }
            }
            .addOnFailureListener { e ->
                Log.w(TAG, "OCR 실패: ${e.message}")
                emit("ocr", "reqId" to reqId, "error" to (e.message ?: "ocr_failed"))
            }
    }

    /* ==== v279 📷 카메라 QR — ML Kit Barcode(qr_code)로 사진 속 QR 값을 읽는다 ==== */
    private fun runQrScan(dataUrl: String, reqId: String) {
        try {
            val b64 = if (dataUrl.contains("base64,")) dataUrl.substringAfter("base64,") else dataUrl
            val bytes = Base64.decode(b64, Base64.DEFAULT)
            val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
            if (bitmap == null) {
                emit("qr", "reqId" to reqId, "value" to "")
                return
            }
            val opts = BarcodeScannerOptions.Builder()
                .setBarcodeFormats(Barcode.FORMAT_QR_CODE)
                .build()
            val scanner = BarcodeScanning.getClient(opts)
            val image = InputImage.fromBitmap(bitmap, 0)
            scanner.process(image)
                .addOnSuccessListener { codes ->
                    val v = codes.firstOrNull()?.rawValue ?: ""
                    emit("qr", "reqId" to reqId, "value" to v)
                }
                .addOnFailureListener { e ->
                    Log.w(TAG, "v279 QR 스캔 실패: ${e.message}")
                    emit("qr", "reqId" to reqId, "value" to "", "error" to (e.message ?: "qr_failed"))
                }
        } catch (t: Throwable) {
            Log.w(TAG, "v279 QR 스캔 오류: ${t.message}")
            emit("qr", "reqId" to reqId, "value" to "", "error" to (t.message ?: "qr_error"))
        }
    }

    private fun openFirst(intents: List<Intent>, kind: String) {
        for (raw in intents) {
            val i = Intent(raw).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            try {
                startActivity(i)
                emit("intent", "kind" to kind, "ok" to true, "action" to (i.action ?: ""))
                return
            } catch (e: Exception) {
                // 다음 후보로
            }
        }
        emit("intent", "kind" to kind, "ok" to false)
    }
}
