package com.junseongwon.translatorvoice

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import android.util.Log
import androidx.core.app.NotificationCompat

/**
 * 챕터 3 📞 통화 포그라운드 서비스 (M2 초안)
 *  · 통화 중 화면이 꺼져도 마이크·WebRTC 연결을 유지한다 (foregroundServiceType="microphone" — manifest 조각에 있음).
 *  · Android 14(API 34)+ 는 마이크 서비스 시작 시 RECORD_AUDIO 권한이 허용 상태여야 한다.
 *  · 알림은 "통화 중" 상시 표시용이다 — 소리·진동 없는 낮은 중요도 채널을 따로 만든다
 *    (사용자 알림 채널 3종 beechat_sound/vibrate/silent 와는 별개 · 알림음이 울리면 안 되기 때문).
 *
 *  JS: AndroidNative.beechatCallStart(...) → startForegroundService(Intent(ctx, BeeChatCallService::class.java))
 *      AndroidNative.beechatCallEnd() → stopSelf()
 *  ※ 컴파일 검증 전 스켈레톤. manifest 에 <service .BeeChatCallService foregroundServiceType="microphone" /> 추가 필요.
 */
class BeeChatCallService : Service() {
    companion object {
        private const val TAG = "BeeChatCallSvc"
        const val CH_ONGOING = "beechat_call_ongoing"
        const val NOTIF_ID = 34301
        const val ACTION_END = "com.junseongwon.translatorvoice.BEECHAT_CALL_END"
        @Volatile var running = false
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        running = true
        ensureChannel()
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        try {
            val nm = getSystemService(NotificationManager::class.java) ?: return
            if (nm.getNotificationChannel(CH_ONGOING) == null) {
                val ch = NotificationChannel(CH_ONGOING, "BeeChat 통화 중", NotificationManager.IMPORTANCE_LOW).apply {
                    description = "통화가 연결돼 있는 동안만 보이는 상시 알림"
                    setSound(null, null)
                    enableVibration(false)
                }
                nm.createNotificationChannel(ch)
            }
        } catch (t: Throwable) { Log.w(TAG, "채널 실패: ${t.message}") }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_END) {
            stopSelf()
            return START_NOT_STICKY
        }
        val peer = intent?.getStringExtra("peerName") ?: ""
        val open = Intent(Intent.ACTION_VIEW, android.net.Uri.parse(BeeChatNotifications.DEEPLINK_BEECHAT + "?open=call")).apply {
            setClass(this@BeeChatCallService, MainActivity::class.java)
            addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
        }
        val pi = PendingIntent.getActivity(this, NOTIF_ID, open, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val n: Notification = NotificationCompat.Builder(this, CH_ONGOING)
            .setSmallIcon(android.R.drawable.sym_action_call)
            .setContentTitle("📞 BeeChat 통화 중" + (if (peer.isNotBlank()) " · $peer" else ""))
            .setContentText("번역 통화가 연결돼 있어요 · 눌러서 돌아가기")
            .setOngoing(true)
            .setSilent(true)
            .setCategory(NotificationCompat.CATEGORY_CALL)
            .setContentIntent(pi)
            .build()
        try {
            if (Build.VERSION.SDK_INT >= 29) {
                startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
            } else {
                startForeground(NOTIF_ID, n)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "startForeground 실패: ${t.message}")
            stopSelf()
        }
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        running = false
        try { BeeChatCallManager.close() } catch (t: Throwable) { }
        super.onDestroy()
    }
}
