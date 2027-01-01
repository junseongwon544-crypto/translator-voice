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

/**
 * v435 ✈️ 170번 — 앱이 떠 있지 않을 때 공항 지오펜스 EXIT 를 알림으로 알려 준다.
 *  · 알림을 누르면 MainActivity 가 열리며 extra(jb_airport_exit_code)의 공항 코드가
 *    window.jbAirportTaxi.onAirportExit({airportCode}) 로 전달된다.
 *  · Android 13+ POST_NOTIFICATIONS 권한이 없으면 조용히 건너뛴다.
 */
object AirportExitNotifier {
    private const val TAG = "TranslatorVoice"
    const val CHANNEL_ID = "airport_taxi"
    const val NOTIF_ID = 17011
    const val EXTRA_CODE = "jb_airport_exit_code"
    private val CODE_RE = Regex("^[A-Z]{3}$")

    fun notify(ctx: Context, code: String) {
        try {
            if (Build.VERSION.SDK_INT >= 33 &&
                ctx.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                Log.w(TAG, "v435 공항 알림: POST_NOTIFICATIONS 권한 없음")
                return
            }
            val nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as? NotificationManager ?: return
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && nm.getNotificationChannel(CHANNEL_ID) == null) {
                val ch = NotificationChannel(
                    CHANNEL_ID,
                    "June bee 공항 도착 택시 도우미",
                    NotificationManager.IMPORTANCE_HIGH
                )
                ch.description = "공항을 빠져나오면 현지 택시 앱을 1탭으로 열어 드려요"
                nm.createNotificationChannel(ch)
            }
            val safe = if (CODE_RE.matches(code)) code else ""
            val open = Intent(ctx, MainActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                if (safe.isNotEmpty()) putExtra(EXTRA_CODE, safe)
            }
            val piFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M)
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            else PendingIntent.FLAG_UPDATE_CURRENT
            val contentPi = PendingIntent.getActivity(ctx, NOTIF_ID + 1, open, piFlags)
            val title = "공항을 나오셨나요?"
            val text = if (safe.isNotEmpty()) "눌러서 현지 택시 앱을 열어 드려요 · " + safe
            else "눌러서 현지 택시 앱을 열어 드려요"
            val n = NotificationCompat.Builder(ctx, CHANNEL_ID)
                .setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle(title)
                .setContentText(text)
                .setStyle(NotificationCompat.BigTextStyle().bigText(text))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_NAVIGATION)
                .setAutoCancel(true)
                .setContentIntent(contentPi)
                .build()
            try {
                NotificationManagerCompat.from(ctx).notify(NOTIF_ID, n)
            } catch (t: SecurityException) {
                Log.w(TAG, "v435 공항 알림 권한: " + t.message)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v435 공항 알림 실패: " + t.message)
        }
    }
}
