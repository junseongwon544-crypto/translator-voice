package com.junseongwon.translatorvoice

import android.content.Context
import android.os.Build
import android.util.Log
import org.json.JSONObject
import java.io.File
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * 챕터 3 🐞 오류 보내기 1탭 — 기기·버전·최근 오류·최근 동작을 모아 워커로 보낸다 (초안 · v343 적용용)
 *
 *  · 새 엔드포인트를 만들지 않고 기존 워커 `POST /errlog` 를 그대로 쓴다.
 *    계약(work/worker/june-bee-ai.v290.js · v265):
 *      { code ≤32, message ≤500, version ≤32, versionCode, device ≤120, trace ≤8000, ts }  · 본문 ≤16KB
 *      응답 200 { ok:true, id }  ·  IP당 30건/분  ·  최근 200건 · 30일 보관
 *      헤더: Content-Type: application/json · X-JB-App-Token: BuildConfig.JB_APP_TOKEN (soft-check)
 *  · code = "MANUAL_<versionCode>"  → 자동 오류 로그(jb265ErrSend)와 구분된다.
 *  · 개인정보·키 마스킹: AIza… / key=… / Bearer … / sess_… / JWT / 전화번호 / 이메일 / 32자 이상 토큰.
 *  · Crashlytics 가 초기화돼 있으면 같은 내용을 log() 로 남기고 custom key(manual_report, last_code)도 찍는다.
 *
 *  JS 쪽: modules/v342-beechat-error-report.js → window.AndroidNative.beechatSendErrorReport(note, jsTrace)
 *  반환: "ok:<id>" | "fail:<이유>"
 */
object BeeChatErrorReport {
    private const val TAG = "BeeChatErr"
    private const val URL_ERRLOG = "https://june-bee-ai.junseongwon544.workers.dev/errlog"
    private const val MAX_BODY = 15 * 1024

    // ─────────────────────────────────────────────────────────────
    //  마스킹 — JS v265ErrClean 과 같은 규칙 + 세션/JWT
    // ─────────────────────────────────────────────────────────────
    fun mask(input: String?): String {
        var s = input ?: ""
        try {
            s = s.replace(Regex("AIza[0-9A-Za-z_\\-]{8,}"), "***")
            s = s.replace(Regex("(?i)([?&]key=)[^&\\s]+"), "$1***")
            s = s.replace(Regex("(?i)(Bearer\\s+)[A-Za-z0-9._\\-]{8,}"), "$1***")
            s = s.replace(Regex("sess_[0-9a-fA-F]{8,}"), "sess_***")
            s = s.replace(Regex("eyJ[A-Za-z0-9_\\-]{10,}\\.[A-Za-z0-9_\\-]{10,}\\.[A-Za-z0-9_\\-]{6,}"), "***jwt***")
            // 한국·국제 전화번호 모양
            s = s.replace(Regex("\\+?\\d[\\d\\s\\-]{8,}\\d")) { m -> m.value.replace(Regex("\\d"), "*") }
            s = s.replace(Regex("[A-Za-z0-9._%+\\-]+@[A-Za-z0-9.\\-]+\\.[A-Za-z]{2,}"), "***@***")
            s = s.replace(Regex("[A-Za-z0-9_\\-]{32,}"), "***")
        } catch (t: Throwable) { }
        return s
    }

    private fun clip(s: String, max: Int): String = if (s.length > max) s.substring(0, max) else s

    // ─────────────────────────────────────────────────────────────
    //  기기·버전 정보
    // ─────────────────────────────────────────────────────────────
    private fun deviceLine(): String =
        clip((Build.MANUFACTURER + " " + Build.MODEL + " / Android " + Build.VERSION.RELEASE + " (API " + Build.VERSION.SDK_INT + ")"), 120)

    private fun readFileTail(f: File, max: Int): String {
        return try {
            if (!f.exists()) return ""
            val t = f.readText()
            if (t.length > max) t.substring(t.length - max) else t
        } catch (t: Throwable) { "" }
    }

    /** Kotlin 이 가진 최근 오류·동작 기록(기존 🐛 복사 버튼의 crashBundleText 와 같은 소스)을 한 덩어리로 */
    fun buildTrace(ctx: Context, jsTrace: String, note: String): String {
        val sb = StringBuilder()
        val now = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(Date())
        sb.append("when=").append(now).append('\n')
        sb.append("version=").append(BuildConfig.VERSION_NAME).append(" (").append(BuildConfig.VERSION_CODE).append(")\n")
        sb.append("device=").append(deviceLine()).append('\n')
        try { sb.append("native=android\n") } catch (t: Throwable) { }
        try { sb.append("notifMode=").append(BeeChatNotifications.mode(ctx)).append('\n') } catch (t: Throwable) { }
        try { sb.append("canFullScreen=").append(BeeChatNotifications.canUseFullScreenIntent(ctx)).append('\n') } catch (t: Throwable) { }

        val crash = File(ctx.filesDir, "last_crash.txt")
        val crashPrev = File(ctx.filesDir, "last_crash_prev.txt")
        val trace = File(ctx.filesDir, "jb_trace.txt")

        if (crash.exists()) sb.append("\n=== last_crash.txt ===\n").append(clip(readFileTail(crash, 3500), 3500)).append('\n')
        if (crashPrev.exists()) sb.append("\n=== last_crash_prev.txt ===\n").append(clip(readFileTail(crashPrev, 1500), 1500)).append('\n')
        val tr = readFileTail(trace, 2500)
        if (tr.isNotBlank()) sb.append("\n=== jb_trace.txt (tail) ===\n").append(tr).append('\n')
        if (jsTrace.isNotBlank()) sb.append("\n=== JS 진단 ===\n").append(clip(jsTrace, 2500)).append('\n')
        if (note.isNotBlank()) sb.append("\n=== 사용자 메모 ===\n").append(note).append('\n')

        return clip(mask(sb.toString()), 8000)
    }

    // ─────────────────────────────────────────────────────────────
    //  전송 (동기 · JS 다리 스레드에서 불린다 · 타임아웃 짧게)
    // ─────────────────────────────────────────────────────────────
    fun send(ctx: Context, note: String, jsTrace: String): String {
        val vc = BuildConfig.VERSION_CODE
        val code = clip("MANUAL_" + vc, 32)
        val message = clip(mask(note.ifBlank { "사용자가 🐞 오류 보내기를 눌렀어요" }), 500)
        val trace = buildTrace(ctx, jsTrace, note)

        // Crashlytics 에도 흔적 (0원 · 초기화 안 됐으면 조용히 무시)
        try {
            if (com.google.firebase.FirebaseApp.getApps(ctx).isNotEmpty()) {
                val fc = com.google.firebase.crashlytics.FirebaseCrashlytics.getInstance()
                fc.log("manual-report " + code + " " + clip(message, 200))
                fc.setCustomKey("manual_report_code", code)
            }
        } catch (t: Throwable) { }

        val body = JSONObject()
            .put("code", code)
            .put("message", message)
            .put("version", clip(BuildConfig.VERSION_NAME, 32))
            .put("versionCode", vc)
            .put("device", deviceLine())
            .put("trace", trace)
            .put("ts", System.currentTimeMillis())
            .toString()

        if (body.toByteArray(Charsets.UTF_8).size > MAX_BODY) {
            // 16KB 제한 — trace 를 더 줄여 한 번 더 시도
            val shorter = JSONObject(body).put("trace", clip(trace, 5000)).toString()
            return post(shorter)
        }
        return post(body)
    }

    private fun post(body: String): String {
        var conn: HttpURLConnection? = null
        return try {
            val url = URL(URL_ERRLOG)
            conn = (url.openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 5000
                readTimeout = 6000
                doOutput = true
                setRequestProperty("Content-Type", "application/json; charset=utf-8")
                try {
                    val tok = BuildConfig.JB_APP_TOKEN
                    if (tok.isNotBlank()) setRequestProperty("X-JB-App-Token", tok)
                } catch (t: Throwable) { }
            }
            OutputStreamWriter(conn.outputStream, Charsets.UTF_8).use { it.write(body) }
            val status = conn.responseCode
            val text = try {
                val s = if (status in 200..299) conn.inputStream else conn.errorStream
                s?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: ""
            } catch (t: Throwable) { "" }
            if (status in 200..299) {
                val id = try { JSONObject(text).optString("id", "") } catch (t: Throwable) { "" }
                Log.i(TAG, "errlog 접수 status=$status id=$id")
                "ok:" + id
            } else {
                Log.w(TAG, "errlog 실패 status=$status")
                "fail:http_" + status
            }
        } catch (t: Throwable) {
            Log.w(TAG, "errlog 예외: ${t.message}")
            "fail:" + (t.message ?: "network")
        } finally {
            try { conn?.disconnect() } catch (t: Throwable) { }
        }
    }

    /** JsBridge.beechatSendErrorReport() 에서 부른다 */
    fun sendFromBridge(activity: android.app.Activity, note: String, jsTrace: String): String =
        try { send(activity.applicationContext, note, jsTrace) } catch (t: Throwable) { "fail:" + (t.message ?: "exception") }
}
