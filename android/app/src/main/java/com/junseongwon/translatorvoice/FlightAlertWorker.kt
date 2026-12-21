package com.junseongwon.translatorvoice

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.media.RingtoneManager
import android.net.Uri
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.NetworkType
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.net.HttpURLConnection
import java.net.URL
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale
import java.util.concurrent.TimeUnit

/**
 * v202 ✈️ 출발 당일 항공편 지연 · 결항 · 게이트 변경 알림.
 *
 * 준 요청(2026-12-18)
 *   "항공권이 등록되면 앱이 꺼져 있어도 15~30분마다 june-bee-ai?flight= 를 조회해서
 *    지연·결항·게이트 변경이 감지되면 알림을 띄우게, 등록된 항공권이 없으면 예약을 취소"
 *
 *   · 페이지(index.html)가 항공권을 저장·삭제할 때마다 window.AndroidNative.setFlightAlerts(json) 으로
 *     [{ flight:'KE651', date:'2027-03-02', from:'ICN', to:'BKK' }] 을 넘긴다 → jb_flight_alerts 에 적는다
 *   · 이 Worker 는 15분마다(WorkManager 최소 주기) 돌면서 오늘·내일 항공편만 워커에 물어본다
 *       GET https://june-bee-ai.junseongwon544.workers.dev/?flight=KE651
 *       → { ok, cancelled, diverted, departureLocal:'17:20', arrivalLocal:'21:30',
 *           origin:{ gate:'248', terminal:'2' }, destination:{…} }
 *   · 지난번과 달라졌으면(출발 시각 이동 · 결항 · 게이트/터미널 변경) 알림을 한 번만 띄운다
 *       같은 내용을 다시 알리지 않도록 항공편마다 서명(sig)을 jb_flight_alerts_sig 에 적어 둔다
 *   · 등록된 항공권이 하나도 없으면 WorkManager 예약을 취소한다 (배터리·통신을 쓰지 않는다)
 */
class FlightAlertWorker(context: Context, params: WorkerParameters) : Worker(context, params) {

    companion object {
        const val PREFS = "jb_flight_alerts"
        const val KEY_LIST = "flights"          // 페이지가 넘긴 항공권 목록 (JSON 배열 문자열)
        const val KEY_SIG = "sig"               // 항공편별 마지막 알림 서명 (JSON 객체 문자열)
        const val KEY_MODE = "mode"             // 'out' | 'ret' — 지금 보고 있는 모드(안내 문구용)
        const val WORK_NAME = "jb_flight_alert_work"
        // v202: 채널 ID 를 새로 (기존 채널의 소리는 한 번 만들면 바꿀 수 없다) — 귀여운 '준~비~' 소리 전용
        const val CHANNEL_ID = "jb_flight_alert_cute_v1"
        /* v286: 상태별 공항 안내음 4종 — 결항 / 지연 / 게이트 변경 / 회항 (채널마다 소리를 따로 가진다) */
        const val CHANNEL_CANCEL = "jb_flight_alert_cancel_v286"
        const val CHANNEL_DELAY = "jb_flight_alert_delay_v286"
        const val CHANNEL_GATE = "jb_flight_alert_gate_v286"
        const val CHANNEL_DIVERT = "jb_flight_alert_divert_v286"
        const val NOTIF_ID = 17903
        const val API = "https://june-bee-ai.junseongwon544.workers.dev/?flight="

        /** 예약 걸기 — 15분마다 (WorkManager 의 최소 주기) · 네트워크가 있을 때만 */
        fun schedule(context: Context) {
            try {
                val req = PeriodicWorkRequestBuilder<FlightAlertWorker>(15, TimeUnit.MINUTES)
                    .setConstraints(
                        Constraints.Builder()
                            .setRequiredNetworkType(NetworkType.CONNECTED)
                            .build()
                    )
                    .build()
                WorkManager.getInstance(context).enqueueUniquePeriodicWork(
                    WORK_NAME, ExistingPeriodicWorkPolicy.UPDATE, req
                )
            } catch (t: Throwable) {
                Log.w("FlightAlert", "예약 실패: ${t.message}")
            }
        }

        /** 예약 취소 — 등록된 항공권이 없을 때 */
        fun cancel(context: Context) {
            try {
                WorkManager.getInstance(context).cancelUniqueWork(WORK_NAME)
            } catch (t: Throwable) {
                Log.w("FlightAlert", "취소 실패: ${t.message}")
            }
        }

        /** 페이지가 넘긴 JSON 을 적고 예약을 맞춘다 (빈 목록이면 취소) */
        fun sync(context: Context, json: String, mode: String) {
            val p = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            val arr = try { JSONArray(json) } catch (e: Exception) { JSONArray() }
            p.edit().putString(KEY_LIST, arr.toString()).putString(KEY_MODE, mode).apply()
            if (arr.length() > 0) schedule(context) else cancel(context)
        }

        /** v286: 알림 상태 → 채널 ID (결항 > 회항 > 게이트 변경 > 지연) */
        fun channelIdFor(cancelled: Boolean, diverted: Boolean, gate: String, terminal: String): String = when {
            cancelled -> CHANNEL_CANCEL
            diverted -> CHANNEL_DIVERT
            gate.isNotEmpty() || terminal.isNotEmpty() -> CHANNEL_GATE
            else -> CHANNEL_DELAY
        }

        /** v286: 알림 상태 → 공항 안내음 (res/raw/flight_*_chime.mp3) */
        fun soundResFor(cancelled: Boolean, diverted: Boolean, gate: String, terminal: String): Int = when {
            cancelled -> R.raw.flight_cancelled_chime
            diverted -> R.raw.flight_diverted_chime
            gate.isNotEmpty() || terminal.isNotEmpty() -> R.raw.flight_gate_chime
            else -> R.raw.flight_delayed_chime
        }

        /** v286: 채널 이름 — 알림 설정 화면에 상태별로 보인다 */
        fun channelNameFor(channelId: String): String = when (channelId) {
            CHANNEL_CANCEL -> "항공편 결항"
            CHANNEL_DIVERT -> "항공편 회항"
            CHANNEL_GATE -> "항공편 게이트 변경"
            CHANNEL_DELAY -> "항공편 지연"
            else -> "항공편 지연 · 결항"
        }

        fun channelDescFor(channelId: String): String = when (channelId) {
            CHANNEL_CANCEL -> "출발 당일 항공편 결항 공항 안내음"
            CHANNEL_DIVERT -> "출발 당일 항공편 회항 공항 안내음"
            CHANNEL_GATE -> "출발 당일 항공편 게이트 · 터미널 변경 안내음"
            CHANNEL_DELAY -> "출발 당일 항공편 출도착 시각 지연 안내음"
            else -> "출발 당일 항공편 지연·결항·게이트 변경 알림"
        }

        private fun prefs(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    }

    override fun doWork(): Result {
        val ctx = applicationContext
        val p = prefs(ctx)
        val list = try { JSONArray(p.getString(KEY_LIST, "[]") ?: "[]") } catch (e: Exception) { JSONArray() }
        if (list.length() == 0) {
            cancel(ctx)
            return Result.success()
        }
        val sigMap = try { JSONObject(p.getString(KEY_SIG, "{}") ?: "{}") } catch (e: Exception) { JSONObject() }
        var changed = false
        for (i in 0 until list.length()) {
            val row = list.optJSONObject(i) ?: continue
            val flight = (row.optString("flight") ?: "").trim().uppercase(Locale.US)
            if (flight.isEmpty()) continue
            val date = row.optString("date", "")
            if (!todayOrTomorrow(date)) continue          // 오늘·내일 편만 본다
            val res = getJson(API + flight) ?: continue
            if (!res.optBoolean("ok", false)) continue
            val cancelled = res.optBoolean("cancelled", false)
            val diverted = res.optBoolean("diverted", false)
            val dep = res.optString("departureLocal", "")
            val arr = res.optString("arrivalLocal", "")
            val depGate = res.optJSONObject("origin")?.optString("gate", "").orEmpty()
            val depTerm = res.optJSONObject("origin")?.optString("terminal", "").orEmpty()
            val sig = "$dep|$arr|$cancelled|$diverted|$depGate|$depTerm"
            val old = sigMap.optString(flight, "")
            if (old == sig) continue                       // 같은 내용 — 조용히 지나간다
            // 처음 보는 편(첫 조회)은 기준만 적어 두고 알리지 않는다
            if (old.isNotEmpty()) {
                notifyFlight(ctx, flight, cancelled, diverted, dep, arr, depGate, depTerm)
            }
            sigMap.put(flight, sig)
            changed = true
        }
        if (changed) p.edit().putString(KEY_SIG, sigMap.toString()).apply()
        return Result.success()
    }

    /** date(YYYY-MM-DD) 가 오늘·내일이면 true · 비었으면 시도하지 않는다 */
    private fun todayOrTomorrow(date: String): Boolean {
        val d = date.trim()
        if (d.length < 8) return false
        return try {
            val sdf = SimpleDateFormat("yyyy-MM-dd", Locale.US)
            sdf.isLenient = false
            val target = sdf.parse(d.substring(0, 10)) ?: return false
            val cal = Calendar.getInstance()
            val today0 = Calendar.getInstance().apply {
                set(Calendar.HOUR_OF_DAY, 0); set(Calendar.MINUTE, 0)
                set(Calendar.SECOND, 0); set(Calendar.MILLISECOND, 0)
            }
            val diff = target.time - today0.timeInMillis
            val days = Math.floor(diff / (24.0 * 60 * 60 * 1000)).toInt()
            days == 0 || days == 1
        } catch (e: Exception) {
            false
        }
    }

    /** 워커에서 JSON 한 번 받아 오기 (앱의 다른 HTTP 코드와 같이 HttpURLConnection) */
    private fun getJson(urlText: String): JSONObject? {
        var conn: HttpURLConnection? = null
        return try {
            val u = URL(urlText)
            conn = (u.openConnection() as HttpURLConnection).apply {
                requestMethod = "GET"
                connectTimeout = 12000
                readTimeout = 15000
                setRequestProperty("Accept", "application/json")
                try {
                    if (BuildConfig.JB_APP_TOKEN.isNotBlank()) setRequestProperty("X-JB-App-Token", BuildConfig.JB_APP_TOKEN)
                } catch (t: Throwable) { }
            }
            if (conn.responseCode != 200) return null
            val body = BufferedReader(conn.inputStream.bufferedReader()).use { it.readText() }
            JSONObject(body)
        } catch (t: Throwable) {
            Log.w("FlightAlert", "조회 실패: ${t.message}")
            null
        } finally {
            try { conn?.disconnect() } catch (e: Exception) { }
        }
    }

    /** 알림 한 줄 — 결항 > 회항 > 게이트 변경 > 시각 이동 순으로 보여 준다 */
    private fun notifyFlight(
        ctx: Context,
        flight: String,
        cancelled: Boolean,
        diverted: Boolean,
        dep: String,
        arr: String,
        gate: String,
        terminal: String
    ) {
        val title: String
        val text: String
        if (cancelled) {
            title = "🔴 $flight 결항"
            text = "결항으로 표시됐어요 · 항공사에 문의해 주세요"
        } else if (diverted) {
            title = "🟠 $flight 회항"
            text = "다른 공항으로 회항했어요 · 도착 정보를 확인해 주세요"
        } else if (gate.isNotEmpty() || terminal.isNotEmpty()) {
            title = "🛫 $flight 게이트 안내"
            text = (if (terminal.isNotEmpty()) "T$terminal " else "") +
                (if (gate.isNotEmpty()) "게이트 $gate" else "") +
                (if (dep.isNotEmpty()) " · 출발 $dep" else "")
        } else {
            title = "✈️ $flight 시간 변경"
            text = (if (dep.isNotEmpty()) "출발 $dep" else "") + (if (arr.isNotEmpty()) " · 도착 $arr" else "")
        }
        try {
            val nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            /* v286: 상태별 공항 안내음 4종 — 결항 · 지연 · 게이트 변경 · 회항을 각각 다른 채널과 소리로 보낸다
               · 채널마다 소리는 처음 만들 때 정해진다 → 상태별 새 채널 ID(jb_flight_alert_*_v286)로 만든다
               · 기존 채널(jb_flight_alert_cute_v1 · R.raw.flight_alert)은 다른 상태의 폴백으로 남겨 둔다 */
            val chId = channelIdFor(cancelled, diverted, gate, terminal)
            val sndRes = soundResFor(cancelled, diverted, gate, terminal)
            val sndUri = Uri.parse("android.resource://" + ctx.packageName + "/" + sndRes)
            val sound = if (sndUri != null) sndUri else RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION)
            if (Build.VERSION.SDK_INT >= 26) {
                val ch = NotificationChannel(chId, channelNameFor(chId), NotificationManager.IMPORTANCE_HIGH).apply {
                    description = channelDescFor(chId)
                    importance = NotificationManager.IMPORTANCE_HIGH
                    enableVibration(true)
                    vibrationPattern = longArrayOf(0, 350, 200, 350)
                    enableLights(true)
                    try {
                        setSound(
                            sound,
                            AudioAttributes.Builder()
                                .setUsage(AudioAttributes.USAGE_NOTIFICATION)
                                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                                .build()
                        )
                    } catch (t: Throwable) { Log.w("FlightAlert", "알림음 설정 실패: ${t.message}") }
                }
                nm.createNotificationChannel(ch)
            }
            val open = Intent(ctx, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP
            }
            val pi = PendingIntent.getActivity(
                ctx, NOTIF_ID, open,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            val n = NotificationCompat.Builder(ctx, chId)
                .setSmallIcon(android.R.drawable.ic_menu_info_details)
                .setContentTitle(title)
                .setContentText(text)
                .setStyle(NotificationCompat.BigTextStyle().bigText(text))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_EVENT)
                .setDefaults(NotificationCompat.DEFAULT_SOUND or NotificationCompat.DEFAULT_VIBRATE)
                .setSound(sound)
                .setVibrate(longArrayOf(0, 350, 200, 350))
                .setAutoCancel(true)
                .setContentIntent(pi)
                .build()
            nm.notify(NOTIF_ID, n)
        } catch (t: Throwable) {
            Log.w("FlightAlert", "알림 실패: ${t.message}")
        }
    }
}
