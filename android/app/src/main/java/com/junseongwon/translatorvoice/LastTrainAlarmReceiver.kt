package com.junseongwon.translatorvoice

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

/**
 * v179 🔔 숙소 막차 출발 1시간 전 알림 — AlarmManager 가 시각이 되면 이 리시버를 깨운다.
 *
 *  · NotificationCompat 으로 기기 안 로컬 알림을 띄운다 (서버 없음)
 *  · 알림을 탭하면 MainActivity(June bee) 가 열린다 — launchMode=singleTop 이라 이미 떠 있으면 onNewIntent 로 들어온다
 *  · Android 13+ 에서는 POST_NOTIFICATIONS 권한이 허용돼 있을 때만 띄운다
 *  · MainActivity.setLastTrainAlarm / cancelLastTrainAlarm 이 예약·취소를 맡는다
 */
class LastTrainAlarmReceiver : BroadcastReceiver() {

    companion object {
        const val EXTRA_AT = "at_ms"
        const val EXTRA_TITLE = "title"
        const val EXTRA_TEXT = "text"
        const val DEFAULT_TITLE = "🚇🚌 숙소 막차 출발 1시간 전이에요! 지금 준비하세요"
        private const val TAG = "TranslatorVoice"
    }

    override fun onReceive(context: Context, intent: Intent?) {
        if (intent == null || intent.action != MainActivity.ACTION_LT_ALARM) return
        val title = intent.getStringExtra(EXTRA_TITLE)?.takeIf { it.isNotBlank() } ?: DEFAULT_TITLE
        val text = intent.getStringExtra(EXTRA_TEXT)?.takeIf { it.isNotBlank() } ?: title
        try {
            if (Build.VERSION.SDK_INT >= 33 &&
                context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                Log.w(TAG, "last train alarm: POST_NOTIFICATIONS 권한 없음")
                return
            }
            val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as? NotificationManager
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && nm != null &&
                nm.getNotificationChannel(MainActivity.LT_CHANNEL_ID) == null) {
                val ch = NotificationChannel(MainActivity.LT_CHANNEL_ID, "June bee 막차 1시간 전 알림", NotificationManager.IMPORTANCE_HIGH)
                ch.description = "숙소 막차 출발 1시간 전 알림"
                ch.enableVibration(true)
                nm.createNotificationChannel(ch)
            }
            val open = Intent(context, MainActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                putExtra("from_last_train_alarm", true)
            }
            val piFlags = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M)
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE else PendingIntent.FLAG_UPDATE_CURRENT
            val contentPi = PendingIntent.getActivity(context, MainActivity.LT_ALARM_REQ_CODE + 1, open, piFlags)
            val n = NotificationCompat.Builder(context, MainActivity.LT_CHANNEL_ID)
                .setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle(title)
                .setContentText(text)
                .setStyle(NotificationCompat.BigTextStyle().bigText(text))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_ALARM)
                .setDefaults(NotificationCompat.DEFAULT_ALL)
                .setAutoCancel(true)
                .setContentIntent(contentPi)
                .build()
            try {
                NotificationManagerCompat.from(context).notify(MainActivity.LT_NOTIF_ID, n)
            } catch (t: SecurityException) {
                Log.w(TAG, "last train notify perm: ${t.message}")
            }
            // 한 번 울린 뒤에는 예약 시각을 지운다 (다음에 열었을 때 다시 울리지 않게)
            try { context.getSharedPreferences("jb_last_train_alarm", Context.MODE_PRIVATE).edit().remove("alarm_at").apply() } catch (t: Throwable) { }
        } catch (t: Throwable) {
            Log.w(TAG, "last train alarm 실패: ${t.message}")
        }
    }
}
