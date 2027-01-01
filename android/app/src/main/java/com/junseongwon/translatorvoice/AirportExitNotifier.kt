package com.junseongwon.translatorvoice

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import java.util.Locale

/**
 * v437 ✈️ 170번 — 앱이 떠 있지 않을 때 공항 지오펜스 ENTER(도착)·EXIT(터미널 나옴)를 알림으로 알려 준다.
 *  · 문구(7개 국어): "공항 나오셨네요! 숙소까지 택시나 공항버스 찾아 드릴까요?"
 *  · 도착(ENTER) 알림에는 [짐 찾았어 · 이동 수단 찾기] 액션 버튼 — 누르면 MainActivity 가 열리며
 *    같은 공항 코드·action 으로 window.jbAirportTaxi.onAirportExit(JSON) → 이동 수단 선택 시트 바로 열림
 *  · 알림을 누르면 MainActivity 가 열리며 extra(jb_airport_exit_code · jb_airport_transition)의 공항 코드가
 *    window.jbAirportTaxi.onAirportExit({airportCode, transition, …}) 로 전달된다.
 *  · Android 13+ POST_NOTIFICATIONS 권한이 없으면 조용히 건너뛴다.
 */
object AirportExitNotifier {
    private const val TAG = "TranslatorVoice"
    const val CHANNEL_ID = "airport_taxi"
    const val NOTIF_ID = 17011
    const val EXTRA_CODE = "jb_airport_exit_code"
    const val EXTRA_TRANSITION = "jb_airport_transition"
    const val EXTRA_ACTION = "jb_airport_action"
    const val ACTION_TRANSPORT = "transport"
    private val CODE_RE = Regex("^[A-Z]{3}$")

    /** 기기 언어가 7개 국어(ko/en/ja/zh/th/vi/es)면 그 언어, 아니면 한국어 */
    private fun notifLang(): String {
        val l = try { Locale.getDefault().language.lowercase(Locale.ROOT) } catch (e: Exception) { "ko" }
        return when (l) {
            "ko", "en", "ja", "zh", "th", "vi", "es" -> l
            else -> "ko"
        }
    }

    fun notify(ctx: Context, code: String, transition: String = "EXIT") {
        try {
            if (Build.VERSION.SDK_INT >= 33 &&
                ctx.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                Log.w(TAG, "v437 공항 알림: POST_NOTIFICATIONS 권한 없음")
                return
            }
            val nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as? NotificationManager ?: return
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && nm.getNotificationChannel(CHANNEL_ID) == null) {
                val ch = NotificationChannel(
                    CHANNEL_ID,
                    "June bee 공항 도착 택시 도우미",
                    NotificationManager.IMPORTANCE_HIGH
                )
                ch.description = "공항에 도착하거나 공항을 빠져나오면 택시·공항버스를 1탭으로 열어 드려요"
                nm.createNotificationChannel(ch)
            }
            val safe = if (CODE_RE.matches(code)) code else ""
            val tr = if (transition == "ENTER") "ENTER" else "EXIT"
            val lg = notifLang()
            val title = AirportGeofenceTexts.notifyTitle(lg)     // 공항 나오셨네요!
            val body = AirportGeofenceTexts.notifyBody(lg)       // 숙소까지 택시나 공항버스 찾아 드릴까요?
            val actionTx = AirportGeofenceTexts.actionBags(lg)   // 짐 찾았어 · 이동 수단 찾기

            val open = Intent(ctx, MainActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                if (safe.isNotEmpty()) {
                    putExtra(EXTRA_CODE, safe)
                    putExtra(EXTRA_TRANSITION, tr)
                }
            }
            val piFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M)
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            else PendingIntent.FLAG_UPDATE_CURRENT
            val contentPi = PendingIntent.getActivity(ctx, NOTIF_ID + 1, open, piFlags)

            /* v437 — [짐 찾았어 · 이동 수단 찾기] 액션 버튼 (이동 수단 선택 시트 바로 열기) */
            val actionIntent = Intent(ctx, MainActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                if (safe.isNotEmpty()) {
                    putExtra(EXTRA_CODE, safe)
                    putExtra(EXTRA_TRANSITION, tr)
                    putExtra(EXTRA_ACTION, ACTION_TRANSPORT)
                }
            }
            val actionPi = PendingIntent.getActivity(ctx, NOTIF_ID + 2, actionIntent, piFlags)

            val n = NotificationCompat.Builder(ctx, CHANNEL_ID)
                .setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle(title)
                .setContentText(body)
                .setSubText(if (safe.isNotEmpty()) safe else null)
                .setStyle(NotificationCompat.BigTextStyle().bigText(title + " " + body))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_NAVIGATION)
                .setAutoCancel(true)
                .setContentIntent(contentPi)
                .addAction(android.R.drawable.ic_menu_directions, actionTx, actionPi)
                .build()
            try {
                NotificationManagerCompat.from(ctx).notify(NOTIF_ID, n)
            } catch (t: SecurityException) {
                Log.w(TAG, "v437 공항 알림 권한: " + t.message)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v437 공항 알림 실패: " + t.message)
        }
    }
}
