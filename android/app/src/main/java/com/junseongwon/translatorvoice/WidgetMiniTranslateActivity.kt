package com.junseongwon.translatorvoice

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.drawable.ColorDrawable
import android.media.AudioAttributes
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.util.Log
import android.view.Gravity
import android.view.HapticFeedbackConstants
import android.view.WindowManager
import android.widget.TextView
import org.json.JSONArray
import org.json.JSONObject
import org.json.JSONTokener
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.util.Locale
import java.util.concurrent.Executors

/**
 * v181 🐝 June bee — 바탕화면 위 미니 번역 팝업 카드.
 *
 * 준 요청(2026-12-17)
 *   "위젯은 한 칸 안에 수동 모드로 한국어 영어 같이 표기되고 밑에 버튼을 만들 수 있게 해줘.
 *    어플로 연동되는 게 아니고 화면에서 바로 사용할 수 있게"
 *
 * 안드로이드 위젯은 마이크·음성인식·TTS 를 직접 못 돌리므로,
 * 위젯의 🎤 한국어 / 🎤 영어 버튼을 누르면 메인 앱(MainActivity)을 통째로 열지 않고
 * 이 투명 다이얼로그 액티비티만 바탕화면 위에 작은 카드로 바로 띄운다.
 *
 *   · 열리자마자 누른 쪽 언어(한국어 또는 영어)로 SpeechRecognizer 수동 듣기 시작
 *   · 인식된 말을 빠른 구글 번역 API(translate.googleapis.com 등)로 번역해
 *     카드 안에 원문 + 번역문을 크게 표시
 *   · Android TextToSpeech 로 번역문을 즉시 읽어 줌
 *   · 카드 안의 다른 쪽 언어 버튼을 누르면 그 언어로 바로 이어 말하기
 *   · ✕ 닫기 / 바깥 터치 / 뒤로 가기 → 바로 바탕화면으로 돌아간다
 *   · 번역이 끝나면 QuickTranslateWidget.saveRecent() 로 위젯 카드의
 *     최근 한국어/영어 텍스트도 함께 업데이트한다
 *
 *   · v208(2026-12-18 준 요청): 위쪽 🇰🇷 한국어 ▾ ⇄ 🇺🇸 영어 ▾ 언어 선택 줄은 없앤다.
 *     대신 아래 🎤 언어 버튼을 **꾹~ 누르면**(setOnLongClickListener) 그 버튼의 언어 목록이 뜨고,
 *     고르면 버튼 국기·이름과 번역 방향이 바로 바뀐다(짧게 탭은 그대로 그 언어로 듣기).
 */
class WidgetMiniTranslateActivity : Activity() {

    private lateinit var titleView: TextView
    private lateinit var closeBtn: TextView
    private lateinit var statusView: TextView
    private lateinit var srcView: TextView
    private lateinit var tgtView: TextView
    private lateinit var leftBtn: TextView
    private lateinit var rightBtn: TextView
    private lateinit var camBtn: TextView

    private var leftLabel = QuickTranslateWidget.DEFAULT_LEFT
    private var rightLabel = QuickTranslateWidget.DEFAULT_RIGHT
    private var leftCode = QuickTranslateWidget.DEFAULT_LEFT_CODE
    private var rightCode = QuickTranslateWidget.DEFAULT_RIGHT_CODE

    private var listeningSide = "left"      // "left" = 왼쪽 언어로 듣기, "right" = 오른쪽 언어로 듣기
    private var listenCode = "ko"
    private var targetCode = "en"

    /** 듣기·번역 세대 번호 — 언어 버튼을 다시 누르면 올라가고, 늦게 온 옛 결과는 버린다 */
    private var gen = 0

    private var recognizer: SpeechRecognizer? = null
    private var tts: TextToSpeech? = null
    private var ttsReady = false
    private var pendingSpeakText = ""
    private var pendingSpeakCode = ""
    private var destroyed = false

    private val exec = Executors.newSingleThreadExecutor()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        try {
            window?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
            window?.setLayout(
                WindowManager.LayoutParams.MATCH_PARENT,
                WindowManager.LayoutParams.WRAP_CONTENT
            )
            window?.setGravity(Gravity.CENTER)
            window?.addFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND)
            val lp = window?.attributes
            if (lp != null) {
                lp.dimAmount = 0.35f
                window?.attributes = lp
            }
        } catch (e: Exception) {
            Log.w(TAG, "window: ${e.message}")
        }
        // 바깥(바탕화면)을 터치하면 바로 닫힌다
        try { setFinishOnTouchOutside(true) } catch (e: Exception) { }

        setContentView(R.layout.dialog_widget_mini_translate)

        titleView = findViewById(R.id.miniTitle)
        closeBtn = findViewById(R.id.miniCloseBtn)
        statusView = findViewById(R.id.miniStatus)
        srcView = findViewById(R.id.miniSrcText)
        tgtView = findViewById(R.id.miniTgtText)
        leftBtn = findViewById(R.id.miniLeftBtn)
        rightBtn = findViewById(R.id.miniRightBtn)
        camBtn = findViewById(R.id.miniCamBtn)

        leftLabel = QuickTranslateWidget.leftLabel(this)
        rightLabel = QuickTranslateWidget.rightLabel(this)
        leftCode = QuickTranslateWidget.leftCode(this)
        rightCode = QuickTranslateWidget.rightCode(this)

        paintLangLabels()

        closeBtn.setOnClickListener { finish() }
        // v208: 짧게 탭 = 그 버튼 언어로 듣기 시작 (기존과 같다)
        leftBtn.setOnClickListener { startListening("left") }
        rightBtn.setOnClickListener { startListening("right") }
        // v208: 꾹~ 누르기 = 그 버튼의 언어 고르기 (진동 살짝 → 고르면 국기·이름·번역 방향이 바로 바뀐다)
        leftBtn.setOnLongClickListener { v ->
            try { v.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS) } catch (e: Exception) { }
            openLangPicker("left")
            true
        }
        rightBtn.setOnLongClickListener { v ->
            try { v.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS) } catch (e: Exception) { }
            openLangPicker("right")
            true
        }
        // v185: 아래 파란 버튼 — 이 팝업을 닫고 메인 앱의 📸 카메라 번역을 바로 연다
        camBtn.setOnClickListener { openCameraTranslate() }

        initTts()

        val side = try {
            intent?.getStringExtra(QuickTranslateWidget.EXTRA_WIDGET_MIC)
                ?: intent?.getStringExtra(QuickTranslateWidget.EXTRA_MINI_SIDE)
        } catch (e: Exception) { null }
        startListening(if (side == "right") "right" else "left")
    }

    override fun onNewIntent(intent: Intent?) {
        super.onNewIntent(intent)
        setIntent(intent)
        val side = try {
            intent?.getStringExtra(QuickTranslateWidget.EXTRA_WIDGET_MIC)
                ?: intent?.getStringExtra(QuickTranslateWidget.EXTRA_MINI_SIDE)
        } catch (e: Exception) { null }
        startListening(if (side == "right") "right" else "left")
    }

    /** v185: 📸 카메라 번역 — 미니 팝업을 닫고 메인 앱을 카메라 번역으로 연다 */
    private fun openCameraTranslate() {
        try {
            val i = Intent(this, MainActivity::class.java).apply {
                action = QuickTranslateWidget.ACTION_QUICK_MIC
                putExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION, QuickTranslateWidget.WIDGET_ACTION_CAMERA)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT
            }
            startActivity(i)
        } catch (e: Exception) {
            Log.w(TAG, "openCameraTranslate: ${e.message}")
        }
        try { finish() } catch (e: Exception) { }   // 팝업은 깔끔히 닫는다
    }

    // ------------------------------------------------------------------
    // v208 언어 바꾸기 — 미니 팝업 안에서 바로 (앱을 열지 않고)
    //   · 아래 🎤 언어 버튼을 꾹~ 누르면 그 버튼의 언어 목록이 뜬다 (지금 언어에 체크)
    //   · 고르면 버튼 국기·이름과 번역 방향이 바로 바뀐다
    //   · 고른 언어는 위젯과 같은 SharedPreferences(jb_widget_prefs)에 그대로 적어
    //     위젯 카드·메인 앱이 같은 언어를 본다 (QuickTranslateWidget.saveMiniLangs)
    // ------------------------------------------------------------------
    private fun paintLangLabels() {
        try { leftBtn.text = "🎤 " + leftLabel + " ▾" } catch (e: Exception) { }
        try { rightBtn.text = "🎤 " + rightLabel + " ▾" } catch (e: Exception) { }
        // 꾹~ 누르면 언어가 바뀐다는 것을 접근성 설명에도 적어 둔다
        try {
            val hint = getString(R.string.widget_mini_longpress_hint)
            leftBtn.contentDescription = leftLabel + " · " + hint
            rightBtn.contentDescription = rightLabel + " · " + hint
        } catch (e: Exception) { }
    }

    private fun openLangPicker(side: String) {
        val labels = Array(MINI_LANGS.size) { MINI_LANGS[it].second }
        val cur = if (side == "right") rightCode else leftCode
        val checked = MINI_LANGS.indexOfFirst { it.first == cur }.let { if (it < 0) 0 else it }
        try {
            AlertDialog.Builder(this)
                .setTitle(getString(R.string.widget_mini_pick_lang))
                .setSingleChoiceItems(labels, checked) { dialog, which ->
                    try { dialog.dismiss() } catch (e: Exception) { }
                    if (which < 0 || which >= MINI_LANGS.size) return@setSingleChoiceItems
                    val pick = MINI_LANGS[which]
                    applyLang(side, pick.first, pick.second)
                }
                .setNegativeButton(android.R.string.cancel, null)
                .show()
        } catch (e: Exception) {
            Log.w(TAG, "picker: ${e.message}")
        }
    }

    private fun applyLang(side: String, code: String, label: String) {
        if (side == "right") {
            rightCode = code
            rightLabel = label
            if (rightCode == leftCode) leftCode = if (code == "ko") "en" else "ko"
        } else {
            leftCode = code
            leftLabel = label
            if (leftCode == rightCode) rightCode = if (code == "ko") "en" else "ko"
        }
        if (leftCode == rightCode) { if (rightCode == "ko") rightCode = "en" else rightCode = "ko" }
        try { QuickTranslateWidget.saveMiniLangs(applicationContext, leftLabel, rightLabel, leftCode, rightCode) } catch (e: Exception) { }
        paintLangLabels()
        startListening(side)
    }

    // ------------------------------------------------------------------
    // 수동 듣기 — 누른 쪽 언어로 바로 시작
    // ------------------------------------------------------------------
    private fun startListening(side: String) {
        val token = ++gen
        listeningSide = if (side == "right") "right" else "left"
        listenCode = if (listeningSide == "right") rightCode else leftCode
        targetCode = if (listeningSide == "right") leftCode else rightCode

        stopTts()
        paintButtons()
        statusView.text = getString(R.string.widget_mini_listening)
        paintLangLabels()
        srcView.text = getString(R.string.widget_mini_src_ph)
        tgtView.text = getString(R.string.widget_mini_tgt_ph)

        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            statusView.text = getString(R.string.widget_mini_need_perm)
            try { requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), REQ_MIC) } catch (e: Exception) { }
            return
        }
        if (!SpeechRecognizer.isRecognitionAvailable(this)) {
            statusView.text = getString(R.string.widget_mini_no_speech)
            return
        }

        destroyRecognizer()
        val rec = try { SpeechRecognizer.createSpeechRecognizer(this) } catch (e: Exception) { null }
        if (rec == null) {
            statusView.text = getString(R.string.widget_mini_no_speech)
            return
        }
        recognizer = rec
        rec.setRecognitionListener(makeListener(token))

        val stt = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, speakTag(listenCode))
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, speakTag(listenCode))
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3)
            putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, packageName)
        }
        try {
            rec.startListening(stt)
        } catch (e: Exception) {
            Log.w(TAG, "startListening: ${e.message}")
            if (token == gen) statusView.text = getString(R.string.widget_mini_error)
        }
    }

    private fun makeListener(token: Int): RecognitionListener = object : RecognitionListener {
        override fun onReadyForSpeech(params: Bundle?) {
            if (token != gen || destroyed) return
            statusView.text = getString(R.string.widget_mini_listening)
        }

        override fun onBeginningOfSpeech() { }

        override fun onRmsChanged(rmsdB: Float) { }

        override fun onBufferReceived(buffer: ByteArray?) { }

        override fun onEndOfSpeech() {
            if (token != gen || destroyed) return
            statusView.text = getString(R.string.widget_mini_translating)
        }

        override fun onError(error: Int) {
            if (token != gen || destroyed) return
            statusView.text = when (error) {
                SpeechRecognizer.ERROR_NO_MATCH,
                SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> getString(R.string.widget_mini_no_match)
                SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> getString(R.string.widget_mini_need_perm)
                else -> getString(R.string.widget_mini_error)
            }
            srcView.text = getString(R.string.widget_mini_src_ph)
        }

        override fun onResults(results: Bundle?) {
            if (token != gen || destroyed) return
            val list = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
            val heard = list?.firstOrNull { !it.isNullOrBlank() }?.trim().orEmpty()
            if (heard.isEmpty()) {
                statusView.text = getString(R.string.widget_mini_no_match)
                srcView.text = getString(R.string.widget_mini_src_ph)
                return
            }
            srcView.text = heard
            statusView.text = getString(R.string.widget_mini_translating)
            tgtView.text = getString(R.string.widget_mini_tgt_ph)
            translate(heard, listenCode, targetCode, token)
        }

        override fun onPartialResults(partialResults: Bundle?) {
            if (token != gen || destroyed) return
            val list = partialResults?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
            val heard = list?.lastOrNull { !it.isNullOrBlank() }?.trim().orEmpty()
            if (heard.isNotEmpty()) {
                srcView.text = heard
                statusView.text = getString(R.string.widget_mini_listening)
            }
        }

        override fun onEvent(eventType: Int, params: Bundle?) { }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode != REQ_MIC) return
        val granted = grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED
        if (granted) {
            startListening(listeningSide)
        } else {
            statusView.text = getString(R.string.widget_mini_perm_denied)
        }
    }

    private fun paintButtons() {
        val active = Color.parseColor("#FFFFFF")
        val idle = Color.parseColor("#16181D")
        if (listeningSide == "right") {
            rightBtn.setBackgroundResource(R.drawable.widget_mini_btn_active)
            rightBtn.setTextColor(active)
            leftBtn.setBackgroundResource(R.drawable.widget_mini_btn_idle)
            leftBtn.setTextColor(idle)
        } else {
            leftBtn.setBackgroundResource(R.drawable.widget_mini_btn_active)
            leftBtn.setTextColor(active)
            rightBtn.setBackgroundResource(R.drawable.widget_mini_btn_idle)
            rightBtn.setTextColor(idle)
        }
    }

    // ------------------------------------------------------------------
    // 번역 — 빠른 구글 번역 API 사슬 (앱 웹뷰와 같은 순서)
    // ------------------------------------------------------------------
    private fun translate(text: String, from: String, to: String, token: Int) {
        exec.execute {
            val out = translateChain(text, from, to)
            runOnUiThread {
                if (destroyed || token != gen) return@runOnUiThread
                if (out.isNullOrBlank()) {
                    statusView.text = getString(R.string.widget_mini_fail)
                    return@runOnUiThread
                }
                tgtView.text = out
                statusView.text = ""
                // 위젯 카드에도 방금 번역한 원문/번역문을 함께 보여 준다
                val srcLabel = if (from == rightCode) rightLabel else leftLabel
                val tgtLabel = if (to == leftCode) leftLabel else rightLabel
                try {
                    QuickTranslateWidget.saveRecent(applicationContext, text, out, srcLabel, tgtLabel)
                } catch (e: Exception) {
                    Log.w(TAG, "saveRecent: ${e.message}")
                }
                speak(out, to)
            }
        }
    }

    private fun translateChain(text: String, from: String, to: String): String? {
        val sl = locCode(from)
        val tl = locCode(to)
        val q = try { URLEncoder.encode(text, "UTF-8") } catch (e: Exception) { text }
        val urls = listOf(
            "https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=$sl&tl=$tl&q=$q",
            "https://clients5.google.com/translate_a/single?client=dict-chrome-ex&dt=t&sl=$sl&tl=$tl&q=$q",
            "https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=$sl&tl=$tl&q=$q",
            "https://api.mymemory.translated.net/get?q=$q&langpair=$sl%7C$tl"
        )
        for ((i, url) in urls.withIndex()) {
            val raw = httpGet(url) ?: continue
            val parsed = if (i == urls.size - 1) parseMyMemory(raw) else gtxParse(raw)
            if (!parsed.isNullOrBlank() && parsed != "null") return parsed
        }
        return null
    }

    private fun httpGet(url: String): String? {
        var conn: HttpURLConnection? = null
        try {
            conn = (URL(url).openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 1800
                readTimeout = 2400
                setRequestProperty("User-Agent", "Mozilla/5.0")
                setRequestProperty("Accept", "application/json,text/plain,*/*")
            }
            val code = conn.responseCode
            if (code < 200 || code >= 300) return null
            return conn.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        } catch (e: Exception) {
            return null
        } finally {
            try { conn?.disconnect() } catch (e: Exception) { }
        }
    }

    /** 구글 번역 응답은 두 모양: ["문장","문장"] 또는 [[["번역","원문",...],...],...] */
    private fun gtxParse(raw: String): String {
        try {
            val v = JSONTokener(raw).nextValue()
            if (v is String) return v.trim()
            if (v is JSONArray) {
                var flat = v.length() > 0
                for (i in 0 until v.length()) {
                    if (v.opt(i) !is String) { flat = false; break }
                }
                if (flat) {
                    val sb = StringBuilder()
                    for (i in 0 until v.length()) sb.append(v.optString(i, "")).append(' ')
                    return sb.toString().trim()
                }
                val sb = StringBuilder()
                for (k in 0 until v.length()) {
                    val seg = v.opt(k)
                    if (seg is JSONArray) {
                        if (seg.length() > 0 && seg.opt(0) is JSONArray) {
                            for (j in 0 until seg.length()) {
                                val pair = seg.optJSONArray(j) ?: continue
                                val s = pair.optString(0, "")
                                if (s.isNotEmpty() && s != "null") sb.append(s)
                            }
                        } else {
                            val s = seg.optString(0, "")
                            if (s.isNotEmpty() && s != "null") sb.append(s)
                        }
                    }
                }
                return sb.toString().trim()
            }
            if (v is JSONObject) {
                val sentences = v.optJSONArray("sentences")
                if (sentences != null) {
                    val sb = StringBuilder()
                    for (i in 0 until sentences.length()) {
                        sb.append(sentences.optJSONObject(i)?.optString("trans", "") ?: "")
                    }
                    return sb.toString().trim()
                }
                val t = v.optString("translatedText", "").ifBlank { v.optString("trans", "") }
                return t.trim()
            }
        } catch (e: Exception) {
            // 아래 빈 문자열 → 다음 서버로 넘어간다
        }
        return ""
    }

    private fun parseMyMemory(raw: String): String {
        try {
            val o = JSONObject(raw)
            val t = o.optJSONObject("responseData")?.optString("translatedText", "").orEmpty()
            if (t.contains("MYMEMORY WARNING", ignoreCase = true)) return ""
            return t.trim()
        } catch (e: Exception) {
            return ""
        }
    }

    // ------------------------------------------------------------------
    // TTS — 번역문을 즉시 읽어 준다
    // ------------------------------------------------------------------
    private fun initTts() {
        try {
            tts = TextToSpeech(applicationContext) { status ->
                if (status == TextToSpeech.SUCCESS) {
                    ttsReady = true
                    try {
                        tts?.setAudioAttributes(
                            AudioAttributes.Builder()
                                .setUsage(AudioAttributes.USAGE_MEDIA)
                                .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                                .build()
                        )
                    } catch (e: Exception) { }
                    if (pendingSpeakText.isNotEmpty()) {
                        val t = pendingSpeakText
                        val c = pendingSpeakCode
                        pendingSpeakText = ""
                        speakNow(t, c)
                    }
                } else {
                    ttsReady = false
                }
            }
        } catch (e: Exception) {
            ttsReady = false
            Log.w(TAG, "tts init: ${e.message}")
        }
    }

    private fun speak(text: String, code: String) {
        if (text.isBlank()) return
        if (!ttsReady) {
            pendingSpeakText = text
            pendingSpeakCode = code
            return
        }
        speakNow(text, code)
    }

    private fun speakNow(text: String, code: String) {
        val e = tts ?: return
        try {
            val loc = Locale.forLanguageTag(speakTag(code))
            val res = e.setLanguage(loc)
            if (res == TextToSpeech.LANG_MISSING_DATA || res == TextToSpeech.LANG_NOT_SUPPORTED) {
                // 그 언어 음성 데이터가 없으면 글씨만 보여 준다
                return
            }
            e.setSpeechRate(0.95f)
            e.speak(text, TextToSpeech.QUEUE_FLUSH, null, "widget_mini_" + System.currentTimeMillis())
        } catch (ex: Exception) {
            Log.w(TAG, "speak: ${ex.message}")
        }
    }

    private fun stopTts() {
        pendingSpeakText = ""
        try { tts?.stop() } catch (e: Exception) { }
    }

    // ------------------------------------------------------------------
    // 언어 코드 ↔ 발음/번역 코드
    // ------------------------------------------------------------------
    private fun speakTag(code: String): String = when (code) {
        "ko" -> "ko-KR"
        "en" -> "en-US"
        "th" -> "th-TH"
        "vi" -> "vi-VN"
        "ja" -> "ja-JP"
        "zh", "zh-CN" -> "zh-CN"
        "zh-TW" -> "zh-TW"
        "es" -> "es-ES"
        "fr" -> "fr-FR"
        "ru" -> "ru-RU"
        "de" -> "de-DE"
        "it" -> "it-IT"
        "pt" -> "pt-PT"
        "id" -> "id-ID"
        "ms" -> "ms-MY"
        "tl" -> "fil-PH"
        "ar" -> "ar-SA"
        "hi" -> "hi-IN"
        "tr" -> "tr-TR"
        else -> if (code.contains("-")) code else code
    }

    private fun locCode(code: String): String = when (code) {
        "", "auto" -> "ko"
        "zh" -> "zh-CN"
        else -> code
    }

    private fun destroyRecognizer() {
        try {
            recognizer?.cancel()
            recognizer?.destroy()
        } catch (e: Exception) { }
        recognizer = null
    }

    override fun onDestroy() {
        destroyed = true
        gen++
        destroyRecognizer()
        try { tts?.stop() } catch (e: Exception) { }
        try { tts?.shutdown() } catch (e: Exception) { }
        tts = null
        ttsReady = false
        try { exec.shutdownNow() } catch (e: Exception) { }
        super.onDestroy()
    }

    companion object {
        private const val TAG = "WidgetMiniTranslate"
        private const val REQ_MIC = 181

        /** v185 — 미니 팝업에서 바로 고를 수 있는 언어 (이름표는 위젯 버튼과 같은 모양: 🇰🇷 한국어) */
        val MINI_LANGS: List<Pair<String, String>> = listOf(
            "ko" to "🇰🇷 한국어",
            "en" to "🇺🇸 영어",
            "ja" to "🇯🇵 日本語",
            "zh" to "🇨🇳 中文",
            "th" to "🇹🇭 ไทย",
            "vi" to "🇻🇳 Tiếng Việt",
            "es" to "🇪🇸 Español",
            "fr" to "🇫🇷 Français",
            "de" to "🇩🇪 Deutsch",
            "it" to "🇮🇹 Italiano",
            "pt" to "🇵🇹 Português",
            "ru" to "🇷🇺 Русский",
            "ar" to "🇸🇦 العربية",
            "hi" to "🇮🇳 हिन्दी",
            "id" to "🇮🇩 Bahasa Indonesia",
            "ms" to "🇲🇾 Bahasa Melayu",
            "tl" to "🇵🇭 Filipino",
            "km" to "🇰🇭 ខ្មែរ",
            "my" to "🇲🇲 မြန်မာ",
            "lo" to "🇱🇦 ລາວ",
            "ne" to "🇳🇵 नेपाली",
            "mn" to "🇲🇳 Монгол",
            "kk" to "🇰🇿 Қазақ",
            "uz" to "🇺🇿 Oʻzbek",
            "tr" to "🇹🇷 Türkçe",
            "nl" to "🇳🇱 Nederlands",
            "pl" to "🇵🇱 Polski",
            "sv" to "🇸🇪 Svenska",
            "da" to "🇩🇰 Dansk",
            "fi" to "🇫🇮 Suomi",
            "no" to "🇳🇴 Norsk",
            "el" to "🇬🇷 Ελληνικά",
            "he" to "🇮🇱 עברית",
            "uk" to "🇺🇦 Українська",
            "cs" to "🇨🇿 Čeština",
            "hu" to "🇭🇺 Magyar",
            "ro" to "🇷🇴 Română",
            "bg" to "🇧🇬 Български",
            "fa" to "🇮🇷 فارسی",
            "ur" to "🇵🇰 اردو",
            "bn" to "🇧🇩 বাংলা",
            "ta" to "🇮🇳 தமிழ்",
            "sw" to "🇰🇪 Kiswahili"
        )
    }
}
