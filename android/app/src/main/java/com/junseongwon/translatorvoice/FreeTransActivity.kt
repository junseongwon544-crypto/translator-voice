package com.junseongwon.translatorvoice

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.util.Log
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.util.Locale
import java.util.concurrent.Executors

/**
 * v333/v440 🆓 0원 무료 번역기 — 본 앱 WebView·Deepgram 음성 코어와 완전히 분리된 독립 화면.
 *
 *  · STT  : 폰 내장 android.speech.SpeechRecognizer (API 키 0개 · 0원) — 크게 「눌러 말하기」 한 번
 *  · 번역 : Google gtx 무료 엔드포인트 → 실패(429·차단 등)하면 MyMemory 무료 API 자동 폴백 (키 0개)
 *  · TTS  : 폰 내장 TextToSpeech 로 번역문을 상대 언어로 읽어 준다 (🔊 읽어주기 토글)
 *  · 화면 : 1:1 마주보기 분할 — 위쪽 패널은 180° 뒤집어 상대가, 아래쪽 패널은 내가 바로 읽는다
 *  · 언어 : 한국어·English·日本語·中文(简)·ไทย·Tiếng Việt·Español·Русский·Français 9개 (v440 ru 정식 편입) (언어 선택 · ⇄ 바꾸기)
 *
 *  MainActivity(WebView) · DeepgramSpeech · EarphoneForegroundService 는 전혀 건드리지 않는다.
 */
class FreeTransActivity : Activity(), RecognitionListener {

    private data class Lang(val code: String, val label: String, val flag: String, val tag: String, val locale: Locale)

    private data class TransResult(val ok: Boolean, val text: String, val engine: String, val error: String)

    companion object {
        private const val TAG = "FreeTrans"
        private const val REQ_MIC = 3331
        private const val ENGINE_GOOGLE = "G"
        private const val ENGINE_MYMEMORY = "M"

        private val LANGS = listOf(
            Lang("ko", "한국어", "🇰🇷", "ko-KR", Locale.forLanguageTag("ko-KR")),
            Lang("en", "English", "🇺🇸", "en-US", Locale.forLanguageTag("en-US")),
            Lang("ja", "日本語", "🇯🇵", "ja-JP", Locale.forLanguageTag("ja-JP")),
            Lang("zh-CN", "中文(简)", "🇨🇳", "zh-CN", Locale.forLanguageTag("zh-CN")),
            Lang("th", "ไทย", "🇹🇭", "th-TH", Locale.forLanguageTag("th-TH")),
            Lang("vi", "Tiếng Việt", "🇻🇳", "vi-VN", Locale.forLanguageTag("vi-VN")),
            Lang("es", "Español", "🇪🇸", "es-ES", Locale.forLanguageTag("es-ES")),
            Lang("ru", "Русский", "🇷🇺", "ru-RU", Locale.forLanguageTag("ru-RU")),
            Lang("fr", "Français", "🇫🇷", "fr-FR", Locale.forLanguageTag("fr-FR"))
        )

        private val BG = Color.parseColor("#0B1220")
        private val PANEL_MINE = Color.parseColor("#111C2E")
        private val PANEL_OTHER = Color.parseColor("#16233A")
        private val ACCENT = Color.parseColor("#FF6A18")
        private val SKY = Color.parseColor("#0EA5E9")
        private val INK = Color.parseColor("#F8FAFC")
        private val SUB = Color.parseColor("#94A3B8")
        private val SOFT = Color.parseColor("#1E2A3F")
    }

    private val ui = Handler(Looper.getMainLooper())
    private val io = Executors.newSingleThreadExecutor()

    private var srcIdx = 0
    private var dstIdx = 1
    private var listeningSide = -1        // -1 없음 · 0 내 쪽(src) · 1 상대 쪽(dst)
    private var pendingPermSide = -1
    private var translateSeq = 0
    private var readAloud = true

    private var recognizer: SpeechRecognizer? = null
    private var tts: TextToSpeech? = null
    private var ttsReady = false

    private var tvMine: TextView? = null
    private var tvOther: TextView? = null
    private var stMine: TextView? = null
    private var stOther: TextView? = null
    private var btnMine: Button? = null
    private var btnOther: Button? = null
    private var labMine: TextView? = null
    private var labOther: TextView? = null
    private var myLangBtn: Button? = null
    private var otherLangBtn: Button? = null
    private var readBtn: Button? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        try {
            window.statusBarColor = BG
            window.navigationBarColor = BG
        } catch (t: Throwable) { }
        buildUi()
        setupTts()
    }

    /* ==================================================================
       UI — 1:1 마주보기 분할 화면 (위 패널 180° 회전 = 상대 · 아래 패널 = 나)
       ================================================================== */
    private fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()

    private fun rounded(bgColor: Int, radiusDp: Int, strokeColor: Int? = null): GradientDrawable {
        val g = GradientDrawable()
        g.shape = GradientDrawable.RECTANGLE
        g.cornerRadius = dp(radiusDp).toFloat()
        g.setColor(bgColor)
        if (strokeColor != null) g.setStroke(dp(2), strokeColor)
        return g
    }

    private fun makeText(sizeSp: Float, color: Int, bold: Boolean = false, gravity: Int = Gravity.CENTER): TextView {
        val tv = TextView(this)
        tv.textSize = sizeSp
        tv.setTextColor(color)
        tv.gravity = gravity
        tv.setTypeface(Typeface.DEFAULT, if (bold) Typeface.BOLD else Typeface.NORMAL)
        tv.layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        return tv
    }

    private fun makeButton(text: String, bgColor: Int, textSizeSp: Float = 16f): Button {
        val b = Button(this)
        b.text = text
        b.textSize = textSizeSp
        b.setTextColor(Color.WHITE)
        b.setTypeface(Typeface.DEFAULT, Typeface.BOLD)
        b.isAllCaps = false
        b.gravity = Gravity.CENTER
        b.minHeight = dp(64)
        b.setPadding(dp(14), dp(12), dp(14), dp(12))
        b.background = rounded(bgColor, 20)
        b.layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(64))
        return b
    }

    private fun buildUi() {
        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setBackgroundColor(BG)
        root.setPadding(dp(12), dp(14), dp(12), dp(12))

        /* ── 맨 위 줄: 닫기 · 제목 · 읽어주기 ── */
        val top = LinearLayout(this)
        top.orientation = LinearLayout.HORIZONTAL
        top.gravity = Gravity.CENTER_VERTICAL
        val close = TextView(this)
        close.text = "✕"
        close.textSize = 20f
        close.setTextColor(INK)
        close.gravity = Gravity.CENTER
        close.setPadding(dp(8), dp(4), dp(8), dp(4))
        close.setOnClickListener { finish() }
        top.addView(close, LinearLayout.LayoutParams(dp(40), dp(40)))
        val title = makeText(15f, INK, true, Gravity.START)
        title.text = "🆓 0원 무료 번역기"
        top.addView(title, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        readBtn = Button(this).apply {
            textSize = 12f
            setTextColor(INK)
            setTypeface(Typeface.DEFAULT, Typeface.BOLD)
            isAllCaps = false
            setPadding(dp(10), dp(6), dp(10), dp(6))
            minHeight = dp(36)
            minimumHeight = dp(36)
            background = rounded(SOFT, 14)
            setOnClickListener { toggleReadAloud() }
        }
        top.addView(readBtn, LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, dp(38)))
        root.addView(top, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))

        /* ── 언어 줄: 내 언어 ▾ · ⇄ · 상대 언어 ▾ ── */
        val langRow = LinearLayout(this)
        langRow.orientation = LinearLayout.HORIZONTAL
        langRow.gravity = Gravity.CENTER_VERTICAL
        val lpRow = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        lpRow.topMargin = dp(8)
        lpRow.bottomMargin = dp(8)
        myLangBtn = makeButton("", SOFT, 13f).apply {
            layoutParams = LinearLayout.LayoutParams(0, dp(46), 1f)
            minHeight = dp(46)
            minimumHeight = dp(46)
            setOnClickListener { pickLanguage(0) }
        }
        val swap = Button(this).apply {
            text = "⇄"
            textSize = 18f
            setTextColor(INK)
            isAllCaps = false
            minHeight = dp(46)
            minimumHeight = dp(46)
            background = rounded(SOFT, 16)
            setOnClickListener { swapLanguages() }
            contentDescription = "언어 바꾸기"
        }
        otherLangBtn = makeButton("", SOFT, 13f).apply {
            layoutParams = LinearLayout.LayoutParams(0, dp(46), 1f)
            minHeight = dp(46)
            minimumHeight = dp(46)
            setOnClickListener { pickLanguage(1) }
        }
        langRow.addView(myLangBtn)
        langRow.addView(swap, LinearLayout.LayoutParams(dp(48), dp(46)).apply { marginStart = dp(6); marginEnd = dp(6) })
        langRow.addView(otherLangBtn)
        root.addView(langRow, lpRow)

        /* ── 분할 영역 — 위: 상대(180° 회전) · 아래: 나 ── */
        val split = LinearLayout(this)
        split.orientation = LinearLayout.VERTICAL
        root.addView(split, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))

        /* 위 패널 (상대) */
        val otherPanel = LinearLayout(this)
        otherPanel.orientation = LinearLayout.VERTICAL
        otherPanel.gravity = Gravity.CENTER
        otherPanel.setPadding(dp(12), dp(10), dp(12), dp(10))
        otherPanel.background = rounded(PANEL_OTHER, 22)
        otherPanel.rotation = 180f
        labOther = makeText(12f, SUB, true)
        otherPanel.addView(labOther)
        tvOther = makeText(24f, INK, true)
        if (Build.VERSION.SDK_INT >= 26) {
            tvOther!!.setAutoSizeTextTypeUniformWithConfiguration(14, 34, 2, TypedValue.COMPLEX_UNIT_SP)
        }
        otherPanel.addView(tvOther, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        stOther = makeText(11.5f, SUB, false)
        otherPanel.addView(stOther)
        btnOther = makeButton("🎤 눌러 말하기", SKY, 17f)
        btnOther!!.contentDescription = "상대 언어로 눌러 말하기"
        btnOther!!.setOnClickListener { onTalkTap(1) }
        otherPanel.addView(btnOther, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(64)).apply { topMargin = dp(8) })
        split.addView(otherPanel, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f).apply { bottomMargin = dp(6) })

        /* 아래 패널 (나) */
        val minePanel = LinearLayout(this)
        minePanel.orientation = LinearLayout.VERTICAL
        minePanel.gravity = Gravity.CENTER
        minePanel.setPadding(dp(12), dp(10), dp(12), dp(10))
        minePanel.background = rounded(PANEL_MINE, 22)
        labMine = makeText(12f, SUB, true)
        minePanel.addView(labMine)
        tvMine = makeText(24f, INK, true)
        if (Build.VERSION.SDK_INT >= 26) {
            tvMine!!.setAutoSizeTextTypeUniformWithConfiguration(14, 34, 2, TypedValue.COMPLEX_UNIT_SP)
        }
        minePanel.addView(tvMine, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        stMine = makeText(11.5f, SUB, false)
        minePanel.addView(stMine)
        btnMine = makeButton("🎤 눌러 말하기", ACCENT, 17f)
        btnMine!!.contentDescription = "내 언어로 눌러 말하기"
        btnMine!!.setOnClickListener { onTalkTap(0) }
        minePanel.addView(btnMine, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(64)).apply { topMargin = dp(8) })
        split.addView(minePanel, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))

        setContentView(root)
        paintLanguages()
        paintReadButton()
        stMine!!.text = "🎤 폰 내장 STT · 무료 번역 · 0원"
        stOther!!.text = "Tap to talk · built-in STT"
    }

    private fun langOf(side: Int): Lang = if (side == 0) LANGS[srcIdx] else LANGS[dstIdx]

    private fun paintLanguages() {
        val a = LANGS[srcIdx]
        val b = LANGS[dstIdx]
        myLangBtn?.text = a.flag + " " + a.label + " ▾"
        otherLangBtn?.text = b.flag + " " + b.label + " ▾"
        labMine?.text = a.flag + " " + a.label
        labOther?.text = b.flag + " " + b.label
    }

    private fun pickLanguage(which: Int) {
        if (isFinishing || isDestroyed) return   /* v336 크래시 가드 */
        val labels = LANGS.map { it.flag + " " + it.label }.toTypedArray()
        AlertDialog.Builder(this)
            .setTitle(if (which == 0) "내 언어 선택" else "상대 언어 선택")
            .setItems(labels) { _, i ->
                if (which == 0) srcIdx = i else dstIdx = i
                if (srcIdx == dstIdx) {
                    // 같은 언어는 고를 수 없다 — 반대쪽을 자동으로 다음 언어로
                    if (which == 0) dstIdx = (i + 1) % LANGS.size else srcIdx = (i + 1) % LANGS.size
                }
                paintLanguages()
            }
            .setNegativeButton("취소", null)
            .show()
    }

    private fun swapLanguages() {
        val t = srcIdx
        srcIdx = dstIdx
        dstIdx = t
        paintLanguages()
    }

    private fun toggleReadAloud() {
        readAloud = !readAloud
        if (!readAloud) stopTts()
        paintReadButton()
    }

    private fun paintReadButton() {
        readBtn?.text = if (readAloud) "🔊 읽어주기 켬" else "🔇 읽어주기 끔"
    }

    /* ==================================================================
       눌러 말하기 → 폰 내장 SpeechRecognizer (0원)
       ================================================================== */
    private fun onTalkTap(side: Int) {
        if (listeningSide == side) { cancelListening(); return }
        if (listeningSide >= 0) cancelListening()
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            pendingPermSide = side
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), REQ_MIC)
            return
        }
        startListeningNow(side)
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == REQ_MIC) {
            val granted = grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED
            val side = pendingPermSide
            pendingPermSide = -1
            if (granted && side >= 0) startListeningNow(side)
            else statusOf(if (side == 1) 1 else 0).text = "마이크 권한이 필요해요"
        }
    }

    private fun statusOf(side: Int): TextView = if (side == 0) stMine!! else stOther!!

    private fun mainOf(side: Int): TextView = if (side == 0) tvMine!! else tvOther!!

    private fun buttonOf(side: Int): Button = if (side == 0) btnMine!! else btnOther!!

    private fun startListeningNow(side: Int) {
        if (!SpeechRecognizer.isRecognitionAvailable(this)) {
            statusOf(side).text = "이 폰에 음성인식 서비스가 없어요"
            return
        }
        stopTts()
        destroyRecognizer()
        val lang = langOf(side)
        listeningSide = side
        buttonOf(side).text = "● 듣는 중… (멈추기)"
        statusOf(side).text = "듣고 있어요…"
        mainOf(side).text = ""
        try {
            val r = SpeechRecognizer.createSpeechRecognizer(this)
            recognizer = r
            r.setRecognitionListener(this)
            val intent = android.content.Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE, lang.tag)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, lang.tag)
                putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
                putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, packageName)
                putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 800L)
                putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, 600L)
            }
            ui.postDelayed({ try { if (recognizer === r) r.startListening(intent) } catch (t: Throwable) { onSttFail(side, "음성인식을 시작하지 못했어요") } }, 60L)
        } catch (t: Throwable) {
            Log.w(TAG, "startListening 실패: ${t.message}")
            onSttFail(side, "음성인식을 시작하지 못했어요")
        }
    }

    private fun onSttFail(side: Int, msg: String) {
        listeningSide = -1
        buttonOf(side).text = "🎤 눌러 말하기"
        statusOf(side).text = msg
    }

    private fun cancelListening() {
        val side = listeningSide
        try { recognizer?.cancel() } catch (t: Throwable) { }
        destroyRecognizer()
        if (side >= 0) {
            listeningSide = -1
            buttonOf(side).text = "🎤 눌러 말하기"
            statusOf(side).text = "🎤 폰 내장 STT · 무료 번역 · 0원"
        }
    }

    private fun destroyRecognizer() {
        try { recognizer?.destroy() } catch (t: Throwable) { }
        recognizer = null
    }

    private fun firstResult(b: Bundle?): String {
        if (b == null) return ""
        val list = b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
        return (list?.firstOrNull() ?: "").trim()
    }

    /* ---------- RecognitionListener ---------- */
    override fun onReadyForSpeech(params: Bundle?) {
        val s = listeningSide; if (s >= 0) statusOf(s).text = "듣고 있어요… 말해 주세요"
    }

    override fun onBeginningOfSpeech() {
        val s = listeningSide; if (s >= 0) statusOf(s).text = "듣는 중…"
    }

    override fun onRmsChanged(rmsdB: Float) { }

    override fun onBufferReceived(buffer: ByteArray?) { }

    override fun onEndOfSpeech() {
        val s = listeningSide; if (s >= 0) statusOf(s).text = "번역하는 중…"
    }

    override fun onError(error: Int) {
        val s = listeningSide
        if (s < 0) return
        listeningSide = -1
        buttonOf(s).text = "🎤 눌러 말하기"
        statusOf(s).text = sttErrorText(error)
    }

    override fun onResults(results: Bundle?) {
        val s = listeningSide
        listeningSide = -1
        destroyRecognizer()
        if (s < 0) return
        buttonOf(s).text = "🎤 눌러 말하기"
        val heard = firstResult(results)
        if (heard.isEmpty()) {
            statusOf(s).text = "잘 안 들렸어요 · 다시 한 번 말해 주세요"
            return
        }
        mainOf(s).text = heard
        statusOf(s).text = "인식됨"
        translateAndShow(s, heard)
    }

    override fun onPartialResults(partialResults: Bundle?) {
        val s = listeningSide
        if (s < 0) return
        val t = firstResult(partialResults)
        if (t.isNotEmpty()) {
            mainOf(s).text = t
            statusOf(s).text = "듣는 중…"
        }
    }

    override fun onEvent(eventType: Int, params: Bundle?) { }

    private fun sttErrorText(error: Int): String = when (error) {
        SpeechRecognizer.ERROR_NO_MATCH, SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> "다시 한 번 말해 주세요"
        SpeechRecognizer.ERROR_NETWORK, SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "인터넷 연결을 확인해 주세요"
        SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "마이크 권한이 필요해요"
        SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> "잠시 후 다시 눌러 주세요"
        SpeechRecognizer.ERROR_AUDIO -> "마이크를 열지 못했어요"
        else -> "음성인식 오류 ($error)"
    }

    /* ==================================================================
       무료 번역 — Google gtx → 실패 시 MyMemory 폴백 (API 키 0개 · 0원)
       ================================================================== */
    private fun translateAndShow(side: Int, heard: String) {
        val from = langOf(side)
        val to = langOf(1 - side)
        val other = 1 - side
        val seq = ++translateSeq
        statusOf(other).text = "번역하는 중…"
        io.execute {
            val res = translateText(from.code, to.code, heard)
            ui.post {
                if (seq != translateSeq) return@post
                if (res.ok) {
                    mainOf(other).text = res.text
                    statusOf(other).text = if (res.engine == ENGINE_GOOGLE) "✨ Google 무료 번역" else "✨ MyMemory 무료 번역"
                    if (readAloud) speak(res.text, to)
                } else {
                    statusOf(other).text = res.error.ifEmpty { "무료 번역이 잠시 안 돼요 · 인터넷을 확인해 주세요" }
                }
            }
        }
    }

    private fun translateText(sl: String, tl: String, q: String): TransResult {
        if (q.isBlank()) return TransResult(false, "", "", "말한 내용이 없어요")
        try {
            val body = httpGet(gtxUrl(sl, tl, q))
            val out = parseGtx(body)
            if (out != null) return TransResult(true, out, ENGINE_GOOGLE, "")
        } catch (t: Throwable) {
            Log.w(TAG, "gtx 실패: ${t.message}")
        }
        try {
            val body = httpGet(myMemoryUrl(sl, tl, q))
            val out = parseMyMemory(body)
            if (out != null) return TransResult(true, out, ENGINE_MYMEMORY, "")
        } catch (t: Throwable) {
            Log.w(TAG, "MyMemory 실패: ${t.message}")
        }
        return TransResult(false, "", "", "무료 번역 2곳 모두 실패 — 인터넷 확인 후 다시 시도해 주세요")
    }

    /* ==================================================================
       내장 TTS 읽어주기
       ================================================================== */
    private fun setupTts() {
        try {
            tts = TextToSpeech(this) { status ->
                ttsReady = (status == TextToSpeech.SUCCESS)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "TTS 초기화 실패: ${t.message}")
        }
    }

    private fun speak(text: String, lang: Lang) {
        val t = tts ?: return
        if (!ttsReady || !readAloud || text.isBlank()) return
        try {
            val r = t.setLanguage(lang.locale)
            if (r == TextToSpeech.LANG_MISSING_DATA || r == TextToSpeech.LANG_NOT_SUPPORTED) {
                Toast.makeText(this, "${lang.label} 읽어주기 음성이 이 폰에 없어요", Toast.LENGTH_SHORT).show()
                return
            }
            t.speak(text, TextToSpeech.QUEUE_FLUSH, null, "ft-" + System.currentTimeMillis())
        } catch (t2: Throwable) {
            Log.w(TAG, "TTS 말하기 실패: ${t2.message}")
        }
    }

    private fun stopTts() {
        try { tts?.stop() } catch (t: Throwable) { }
    }

    /* ==================================================================
       HTTP · 파싱 (순수 로직 — transtest 에서 검증한 패턴 그대로)
       ================================================================== */
    private fun enc(s: String): String = try {
        URLEncoder.encode(s, "UTF-8").replace("+", "%20")
    } catch (t: Throwable) { s }

    private fun gtxUrl(sl: String, tl: String, q: String): String =
        "https://translate.googleapis.com/translate_a/single?client=gtx&sl=" + enc(sl) +
            "&tl=" + enc(tl) + "&dt=t&q=" + enc(q)

    private fun myMemoryUrl(sl: String, tl: String, q: String): String =
        "https://api.mymemory.translated.net/get?q=" + enc(q) + "&langpair=" + enc(sl + "|" + tl)

    private fun httpGet(urlStr: String): String {
        var conn: HttpURLConnection? = null
        try {
            val c = URL(urlStr).openConnection() as HttpURLConnection
            conn = c
            c.connectTimeout = 5000
            c.readTimeout = 8000
            c.instanceFollowRedirects = true
            c.requestMethod = "GET"
            c.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36")
            c.setRequestProperty("Accept-Language", "ko-KR,ko;q=0.9,en;q=0.8")
            val code = c.responseCode
            if (code != 200) return ""
            val ins: InputStream = c.inputStream
            val bos = ByteArrayOutputStream()
            val buf = ByteArray(4096)
            var total = 0
            while (true) {
                val n = ins.read(buf)
                if (n <= 0) break
                bos.write(buf, 0, n)
                total += n
                if (total > 262144) break
            }
            try { ins.close() } catch (t: Throwable) { }
            return String(bos.toByteArray(), Charsets.UTF_8)
        } finally {
            try { conn?.disconnect() } catch (t: Throwable) { }
        }
    }

    private fun parseGtx(body: String): String? {
        val s = body.trim()
        if (s.isEmpty() || s[0] != '[') return null
        return try {
            val root = JSONArray(s)
            val first = root.optJSONArray(0) ?: return null
            val sb = StringBuilder()
            for (i in 0 until first.length()) {
                val seg = first.optJSONArray(i) ?: continue
                val tr = seg.optString(0, "")
                if (tr.isNotEmpty()) sb.append(tr)
            }
            sb.toString().trim().ifEmpty { null }
        } catch (t: Throwable) { null }
    }

    private fun parseMyMemory(body: String): String? {
        val s = body.trim()
        if (s.isEmpty() || s[0] != '{') return null
        return try {
            val o = JSONObject(s)
            if (o.optBoolean("quotaFinished", false)) return null
            if (o.has("responseStatus") && o.optInt("responseStatus", 0) != 200) return null
            val rd = o.optJSONObject("responseData") ?: return null
            var out = decodeEntities(rd.optString("translatedText", "").trim())
            if (out.isEmpty()) return null
            val low = out.lowercase(Locale.ROOT)
            if (low.startsWith("mymemory warning") || low.contains("query length limit exceeded") ||
                low.contains("invalid language pair") || low.contains("select two")) null else out
        } catch (t: Throwable) { null }
    }

    private fun decodeEntities(s0: String): String {
        if (s0.indexOf('&') < 0) return s0
        return s0.replace("&quot;", "\"").replace("&#39;", "'").replace("&apos;", "'")
            .replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    }

    /* ---------- 생명주기 ---------- */
    override fun onPause() {
        super.onPause()
        cancelListening()
    }

    override fun onDestroy() {
        super.onDestroy()
        try { cancelListening() } catch (t: Throwable) { }
        try { tts?.stop(); tts?.shutdown() } catch (t: Throwable) { }
        tts = null
        try { io.shutdownNow() } catch (t: Throwable) { }
    }
}
