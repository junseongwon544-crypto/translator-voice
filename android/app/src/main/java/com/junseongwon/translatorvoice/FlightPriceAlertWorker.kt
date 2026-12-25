package com.junseongwon.translatorvoice

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.media.AudioAttributes
import android.media.RingtoneManager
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
import java.text.NumberFormat
import java.util.Locale
import java.util.concurrent.TimeUnit

/**
 * v360 🔔 항공권 가격 알림 — 목표가 아래로 떨어지면 로컬 알림.
 *
 * 준 요청(2026-12-25) — Trip.com 가격 알림 팝업처럼 "이 가격이 되면 알려 줘".
 *   · 페이지(modules/v360-flights-detail.js)가 가격 알림을 저장·해제할 때마다
 *     window.AndroidBridge.setFlightPriceAlerts(json) 으로
 *     [{ id:'PUS|PQC|2027-02-27', origin:'PUS', destination:'PQC', fromName:'부산', toName:'푸꾸옥',
 *        target:244000, price:256339, currency:'krw', locale:'ko', departDate:'2027-02-27',
 *        createdAt, lastChecked, lastNotified, lastNotifiedPrice }] 을 넘긴다 → jb_flight_price_alerts 에 적는다
 *   · 이 Worker 는 6시간마다(PeriodicWorkRequest · 네트워크 있을 때만) 돌면서
 *       GET https://june-bee-ai.junseongwon544.workers.dev/flights/deals?origin=<origin>&locale=<lang>&limit=12&intlOnly=1
 *     → destination(있으면 departDate 까지) 이 같은 딜 중 가장 싼 가격을 본다
 *   · price <= target 이면 로컬 알림:  "✈️ 부산 → 푸꾸옥 256,339원!" / "목표가 249,214원 아래로 떨어졌어요. 눌러서 확인하세요"
 *     탭하면 앱이 열리며 MainActivity 가 window.jb360OpenFlights(origin, dest, departDate) 를 불러 특가 목록·상세를 연다
 *   · 같은 노선 중복 알림 방지 — 가격이 더 내려갔거나 24시간이 지났을 때만 다시 알린다
 *   · 등록된 알림이 없으면 WorkManager 예약을 취소한다 (배터리·통신 0)
 *   · WorkManager 주기(6시간)는 폰 절전 설정에 따라 늦어질 수 있다 — 화면에도 그렇게 안내한다
 *   · 새 권한 없음 — 알림은 기존 POST_NOTIFICATIONS 흐름만 재사용 (정확 알람 같은 과도한 권한은 추가하지 않는다)
 */
class FlightPriceAlertWorker(context: Context, params: WorkerParameters) : Worker(context, params) {

    companion object {
        const val PREFS = "jb_flight_price_alerts"
        const val KEY_LIST = "alerts"            // 페이지가 넘긴 알림 목록 (JSON 배열 문자열)
        const val WORK_NAME = "jb_flight_price_alert_work"
        const val CHANNEL_ID = "jb_flight_price_alert_v1"
        const val NOTIF_ID = 17904
        const val API = "https://june-bee-ai.junseongwon544.workers.dev/flights/deals"
        const val PERIOD_HOURS = 6L              // 하루 4번 확인 (WorkManager 최소 주기 15분)
        const val REALERT_AFTER_MS = 24L * 60 * 60 * 1000
        const val EXTRA_OPEN_FLIGHTS = "jb_open_flights"
        const val EXTRA_ORIGIN = "jb_open_flights_origin"
        const val EXTRA_DEST = "jb_open_flights_dest"
        const val EXTRA_DEPART = "jb_open_flights_depart"

        /** 예약 걸기 — 6시간마다 · 네트워크가 있을 때만 */
        fun schedule(context: Context) {
            try {
                val req = PeriodicWorkRequestBuilder<FlightPriceAlertWorker>(PERIOD_HOURS, TimeUnit.HOURS)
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
                Log.w("FlightPriceAlert", "예약 실패: ${t.message}")
            }
        }

        /** 예약 취소 — 켜 둔 가격 알림이 없을 때 */
        fun cancel(context: Context) {
            try {
                WorkManager.getInstance(context).cancelUniqueWork(WORK_NAME)
            } catch (t: Throwable) {
                Log.w("FlightPriceAlert", "취소 실패: ${t.message}")
            }
        }

        /** 페이지가 넘긴 JSON 을 적고 예약을 맞춘다 (빈 목록이면 취소) */
        fun sync(context: Context, json: String) {
            val p = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            val arr = try { JSONArray(json) } catch (e: Exception) { JSONArray() }
            p.edit().putString(KEY_LIST, arr.toString()).apply()
            if (arr.length() > 0) schedule(context) else cancel(context)
        }

        /** 지금 켜 둔 알림 목록 (설정 화면 표시용) */
        fun load(context: Context): String = try {
            context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY_LIST, "[]") ?: "[]"
        } catch (t: Throwable) {
            "[]"
        }

        /** 금액 표기 — 페이지(modules/v347-flights.js fmtMoney)와 같은 규칙 */
        fun fmtPrice(amount: Double, currency: String): String {
            val v = Math.round(amount)
            val cur = currency.ifEmpty { "krw" }.lowercase(Locale.US)
            val num = NumberFormat.getIntegerInstance(Locale.US).format(v)
            return when (cur) {
                "krw" -> num + "원"
                "usd" -> "$" + num
                "jpy" -> "¥" + num
                "cny" -> "CN¥" + num
                "thb" -> "฿" + num
                "vnd" -> num + "₫"
                "eur" -> "€" + num
                else -> num
            }
        }
    }

    override fun doWork(): Result {
        val ctx = applicationContext
        val p = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val arr = try { JSONArray(p.getString(KEY_LIST, "[]") ?: "[]") } catch (e: Exception) { JSONArray() }
        if (arr.length() == 0) {
            cancel(ctx)
            return Result.success()
        }
        val now = System.currentTimeMillis()
        var changed = false
        for (i in 0 until arr.length()) {
            val a = arr.optJSONObject(i) ?: continue
            val origin = a.optString("origin", "").trim().uppercase(Locale.US)
            val dest = a.optString("destination", "").trim().uppercase(Locale.US)
            val target = a.optDouble("target", 0.0)
            if (origin.isEmpty() || dest.isEmpty() || !(target > 0.0)) continue
            val depart = a.optString("departDate", "").trim()
            val locale = a.optString("locale", "ko").ifEmpty { "ko" }
            val currency = a.optString("currency", "krw").ifEmpty { "krw" }
            val res = getJson(API + "?origin=" + origin + "&locale=" + locale + "&limit=12&intlOnly=1") ?: continue
            if (!res.optBoolean("ok", false)) continue
            val deals = res.optJSONArray("deals") ?: continue
            var best = Double.MAX_VALUE
            var fallbackBest = Double.MAX_VALUE
            for (j in 0 until deals.length()) {
                val d = deals.optJSONObject(j) ?: continue
                if (!d.optString("destination", "").equals(dest, ignoreCase = true)) continue
                val price = d.optDouble("price", 0.0)
                if (!(price > 0.0)) continue
                if (price < fallbackBest) fallbackBest = price
                val dd = d.optString("departDate", "").take(10)
                if (depart.isNotEmpty() && dd != depart.take(10)) continue
                if (price < best) best = price
            }
            /* departDate 가 있는 알림: 그 날짜 딜 우선, 없으면 노선(destination) 전체 최저가로 감시 */
            if (!(best < Double.MAX_VALUE)) best = fallbackBest
            a.put("lastChecked", now)
            changed = true
            if (!(best < Double.MAX_VALUE)) continue
            if (best <= target) {
                val lastNotified = a.optLong("lastNotified", 0L)
                val lastPrice = a.optDouble("lastNotifiedPrice", Double.MAX_VALUE)
                val cooled = lastNotified == 0L || (now - lastNotified) >= REALERT_AFTER_MS
                val cheaper = best < lastPrice - 0.5
                /* 같은 노선 중복 알림 방지 — 가격이 더 내려갔거나 24시간 지났을 때만 재알림 */
                if (cooled || cheaper) {
                    notifyDrop(ctx, a, best, target, currency)
                    a.put("lastNotified", now)
                    a.put("lastNotifiedPrice", best)
                }
            }
        }
        if (changed) p.edit().putString(KEY_LIST, arr.toString()).apply()
        return Result.success()
    }

    /** 워커에서 JSON 한 번 받아 오기 (FlightAlertWorker 와 같은 HttpURLConnection 방식) */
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
            Log.w("FlightPriceAlert", "조회 실패: ${t.message}")
            null
        } finally {
            try { conn?.disconnect() } catch (e: Exception) { }
        }
    }

    /** 가격 알림 한 줄 — 탭하면 앱이 열리며 특가 목록·상세(노선)로 간다 */
    private fun notifyDrop(ctx: Context, a: JSONObject, price: Double, target: Double, currency: String) {
        try {
            val from = a.optString("fromName", "").ifEmpty { a.optString("origin", "") }
            val to = a.optString("toName", "").ifEmpty { a.optString("destination", "") }
            val title = "✈️ " + from + " → " + to + " " + fmtPrice(price, currency) + "!"
            val text = "목표가 " + fmtPrice(target, currency) + " 아래로 떨어졌어요. 눌러서 확인하세요"
            val nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (Build.VERSION.SDK_INT >= 26) {
                val ch = NotificationChannel(CHANNEL_ID, "항공권 가격 알림", NotificationManager.IMPORTANCE_HIGH).apply {
                    description = "목표가 아래로 떨어진 항공권 가격 알림"
                    enableVibration(true)
                    vibrationPattern = longArrayOf(0, 300, 180, 300)
                    enableLights(true)
                    try {
                        setSound(
                            RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION),
                            AudioAttributes.Builder()
                                .setUsage(AudioAttributes.USAGE_NOTIFICATION)
                                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                                .build()
                        )
                    } catch (t: Throwable) { Log.w("FlightPriceAlert", "알림음 설정 실패: ${t.message}") }
                }
                nm.createNotificationChannel(ch)
            }
            val open = Intent(ctx, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP
                putExtra(EXTRA_OPEN_FLIGHTS, true)
                putExtra(EXTRA_ORIGIN, a.optString("origin", "PUS"))
                putExtra(EXTRA_DEST, a.optString("destination", ""))
                putExtra(EXTRA_DEPART, a.optString("departDate", ""))
            }
            val pi = PendingIntent.getActivity(
                ctx, NOTIF_ID, open,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            val n = NotificationCompat.Builder(ctx, CHANNEL_ID)
                .setSmallIcon(android.R.drawable.ic_menu_info_details)
                .setContentTitle(title)
                .setContentText(text)
                .setStyle(NotificationCompat.BigTextStyle().bigText(text))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_EVENT)
                .setAutoCancel(true)
                .setContentIntent(pi)
                .build()
            nm.notify(NOTIF_ID, n)
        } catch (t: Throwable) {
            Log.w("FlightPriceAlert", "알림 실패: ${t.message}")
        }
    }
}
