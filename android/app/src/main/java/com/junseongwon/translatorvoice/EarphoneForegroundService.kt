package com.junseongwon.translatorvoice

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.media.session.MediaSession
import android.media.session.PlaybackState
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import android.util.Log
import android.view.KeyEvent

/**
 * v221 🎧 이어폰 모드 PRO — 화면을 끄거나 주머니에 넣어도 Deepgram 스트리밍과 TTS 통역이
 * 끊기지 않게 해 주는 포그라운드 마이크 서비스 + PARTIAL_WAKE_LOCK.
 *
 *  · foregroundServiceType="microphone" — 매니페스트의 FOREGROUND_SERVICE_MICROPHONE(일반 권한)과
 *    이미 있던 RECORD_AUDIO 런타임 권한을 쓴다. 새 민감 권한은 추가하지 않는다.
 *  · PARTIAL_WAKE_LOCK — CPU 를 깨워 둔다 (화면은 그대로 꺼진 상태).
 *  · 모드를 끄면 MainActivity.setEarphoneMode(false) 가 즉시 stop() → onDestroy 에서 WakeLock 해제.
 *  · 알림의 ⏹️ 끄기 동작은 페이지(jb221EarStop)로 보내 PIN 없이도 일반 종료가 되지만
 *    사이렌·SOS 추적 중지는 이 서비스가 아니라 #v220PinModal(4자리 PIN)이 담당한다.
 */
class EarphoneForegroundService : Service() {

    companion object {
        private const val TAG = "EarphoneFGS"
        const val CHANNEL_ID = "june_bee_earphone_mode"
        const val NOTIF_ID = 71072
        const val ACTION_STOP = "com.junseongwon.translatorvoice.STOP_EARPHONE_MODE"
        // v222 👆 이어폰 원터치 차례 바꾸기 — MediaSession 태그
        const val MEDIA_TAG = "JuneBeeEarphoneMode"
        // v230: 서비스가 시작~종료로 살아 있는 동안 CPU 가 잠들지 않게 — 만료 타임아웃 없이 잡고 onDestroy 에서 해제한다
        private const val WAKELOCK_TAG = "JuneBee:EarphoneMode"

        @Volatile
        var running: Boolean = false
            private set

        fun start(ctx: Context): Boolean {
            return try {
                val i = Intent(ctx, EarphoneForegroundService::class.java)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    ctx.startForegroundService(i)
                } else {
                    ctx.startService(i)
                }
                true
            } catch (e: Exception) {
                Log.w(TAG, "start 실패: ${e.message}")
                false
            }
        }

        fun stop(ctx: Context) {
            try {
                ctx.stopService(Intent(ctx, EarphoneForegroundService::class.java))
            } catch (e: Exception) {
                Log.w(TAG, "stop 실패: ${e.message}")
            }
        }
    }

    private var wakeLock: PowerManager.WakeLock? = null
    private var mediaSession: MediaSession? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        /* v336 🛡️ startForeground·알림 생성 예외(백그라운드 시작 제한·권한 등)로 앱이 닫히지 않게 전체를 감싼다 */
        try {
            if (intent?.action == ACTION_STOP) {
                // 알림에서 끄기 — 서비스만 내린다 (사이렌·SOS 추적은 PIN 전용 그대로)
                stopSelf()
                return START_NOT_STICKY
            }
            running = true
            createChannel()
            startForegroundCompat()
            acquireWakeLock()
            startMediaSession()
            Log.i(TAG, "이어폰 모드 포그라운드 서비스 시작")
        } catch (t: Throwable) {
            Log.w(TAG, "v336 onStartCommand 실패: ${t.message}")
            running = false
            try { stopSelf() } catch (t2: Throwable) { }
        }
        return START_NOT_STICKY
    }

    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try {
                val nm = getSystemService(NotificationManager::class.java)
                if (nm != null && nm.getNotificationChannel(CHANNEL_ID) == null) {
                    val ch = NotificationChannel(
                        CHANNEL_ID,
                        "June bee 이어폰 모드",
                        NotificationManager.IMPORTANCE_LOW
                    )
                    ch.description = "화면을 꺼도 이어폰 모드 통역이 계속 동작해요"
                    ch.setShowBadge(false)
                    nm.createNotificationChannel(ch)
                }
            } catch (e: Exception) {
                Log.w(TAG, "channel: ${e.message}")
            }
        }
    }

    private fun pendingFlags(): Int {
        return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        } else {
            PendingIntent.FLAG_UPDATE_CURRENT
        }
    }

    private fun buildNotification(): Notification {
        val open = Intent(this, MainActivity::class.java).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
        }
        val pi = PendingIntent.getActivity(this, 0, open, pendingFlags())
        val stopIntent = Intent(this, EarphoneForegroundService::class.java).apply { action = ACTION_STOP }
        val stopPi = PendingIntent.getService(this, 1, stopIntent, pendingFlags())
        val b = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
        return b
            .setContentTitle("🎧 June bee 이어폰 모드")
            .setContentText("말하면 자동으로 통역해요 · 화면을 꺼도 계속 동작")
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentIntent(pi)
            .addAction(0, "끄기", stopPi)
            .setOngoing(true)
            .build()
    }

    private fun startForegroundCompat() {
        val n = try { buildNotification() } catch (t: Throwable) {
            Log.w(TAG, "v336 알림 생성 실패: ${t.message}")
            stopSelf()
            return
        }
        if (Build.VERSION.SDK_INT >= 29) {
            try {
                // v230: 포그라운드 마이크 서비스 — FOREGROUND_SERVICE_TYPE_MICROPHONE 으로 동작 (매니페스트 foregroundServiceType="microphone")
                startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
                return
            } catch (e: Exception) {
                Log.w(TAG, "startForeground microphone: ${e.message}")
            }
        }
        try {
            startForeground(NOTIF_ID, n)
        } catch (e: Exception) {
            Log.w(TAG, "startForeground: ${e.message}")
            stopSelf()
        }
    }

    private fun acquireWakeLock() {
        try {
            if (wakeLock == null) {
                val pm = getSystemService(Context.POWER_SERVICE) as? PowerManager ?: return
                wakeLock = pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, WAKELOCK_TAG).apply {
                    setReferenceCounted(false)
                }
            }
            val wl = wakeLock
            if (wl != null && !wl.isHeld) {
                // v230: 서비스 시작~종료까지 확실히 유지 (타임아웃 없이) · 해제는 onDestroy 에서
                wl.acquire()
                Log.i(TAG, "PARTIAL_WAKE_LOCK 획득 (서비스 종료까지 유지)")
            }
        } catch (e: Exception) {
            Log.w(TAG, "WakeLock 획득 실패: ${e.message}")
        }
    }

    private fun releaseWakeLock() {
        try {
            val wl = wakeLock
            if (wl != null && wl.isHeld) wl.release()
            Log.i(TAG, "PARTIAL_WAKE_LOCK 해제")
        } catch (e: Exception) {
            Log.w(TAG, "WakeLock 해제 실패: ${e.message}")
        }
        wakeLock = null
    }

    /* ==== v222 👆 이어폰 원터치 차례 바꾸기 — MediaSession 미디어 버튼 → MainActivity WebView JS ====
       · setActive(true) + PlaybackState.STATE_PLAYING 으로 안드로이드가 미디어 버튼을 이 세션으로 보내게 한다
       · KEYCODE_MEDIA_PLAY_PAUSE · PLAY · PAUSE · HEADSETHOOK · NEXT · PREVIOUS 를 가로채
         MainActivity.dispatchEarphoneOneTouch(keyCode) 로 넘긴다 (JS window.jb222EarphoneSwapTurn)
       · 이어폰 모드 OFF → stopSelf → onDestroy → setActive(false) + release() */
    private fun startMediaSession() {
        if (mediaSession != null) return
        try {
            val ms = MediaSession(this, MEDIA_TAG)
            ms.setCallback(object : MediaSession.Callback() {
                override fun onMediaButtonEvent(mediaButtonIntent: Intent): Boolean {
                    val ev = keyEventOf(mediaButtonIntent)
                    val code = ev?.keyCode ?: 0
                    if (ev != null && isOneTouchKey(code)) {
                        if (ev.action == KeyEvent.ACTION_DOWN) {
                            MainActivity.dispatchEarphoneOneTouch(code)
                        }
                        return true
                    }
                    return super.onMediaButtonEvent(mediaButtonIntent)
                }
                override fun onPlay() { MainActivity.dispatchEarphoneOneTouch(KeyEvent.KEYCODE_MEDIA_PLAY) }
                override fun onPause() { MainActivity.dispatchEarphoneOneTouch(KeyEvent.KEYCODE_MEDIA_PAUSE) }
                override fun onSkipToNext() { MainActivity.dispatchEarphoneOneTouch(KeyEvent.KEYCODE_MEDIA_NEXT) }
                override fun onSkipToPrevious() { MainActivity.dispatchEarphoneOneTouch(KeyEvent.KEYCODE_MEDIA_PREVIOUS) }
                override fun onStop() { MainActivity.dispatchEarphoneOneTouch(KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE) }
                /* v332 👆 이어폰 양쪽 터치 보강 — 되감기·빨리감기(양쪽 터치·길게)도 한 번 터치로 받는다 */
                override fun onRewind() { MainActivity.dispatchEarphoneOneTouch(KeyEvent.KEYCODE_MEDIA_REWIND) }
                override fun onFastForward() { MainActivity.dispatchEarphoneOneTouch(KeyEvent.KEYCODE_MEDIA_FAST_FORWARD) }
            }, Handler(Looper.getMainLooper()))
            val actions = PlaybackState.ACTION_PLAY_PAUSE or PlaybackState.ACTION_PLAY or
                PlaybackState.ACTION_PAUSE or PlaybackState.ACTION_SKIP_TO_NEXT or
                PlaybackState.ACTION_SKIP_TO_PREVIOUS or PlaybackState.ACTION_STOP or
                PlaybackState.ACTION_REWIND or PlaybackState.ACTION_FAST_FORWARD
            val state = PlaybackState.Builder()
                .setActions(actions)
                .setState(PlaybackState.STATE_PLAYING, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 1f)
                .build()
            ms.setPlaybackState(state)
            try {
                ms.setFlags(MediaSession.FLAG_HANDLES_MEDIA_BUTTONS or MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS)
            } catch (e0: Exception) { }
            ms.isActive = true
            mediaSession = ms
            Log.i(TAG, "v222 MediaSession 활성 — 이어폰 원터치 차례 바꾸기")
        } catch (e: Exception) {
            Log.w(TAG, "MediaSession 시작 실패: ${e.message}")
        }
    }

    private fun stopMediaSession() {
        val ms = mediaSession ?: return
        mediaSession = null
        try { ms.isActive = false } catch (e0: Exception) { }
        try { ms.setCallback(null) } catch (e1: Exception) { }
        try { ms.release() } catch (e2: Exception) { }
        Log.i(TAG, "v222 MediaSession 해제")
    }

    private fun keyEventOf(intent: Intent?): KeyEvent? {
        if (intent == null) return null
        return try {
            if (Build.VERSION.SDK_INT >= 33) intent.getParcelableExtra(Intent.EXTRA_KEY_EVENT, KeyEvent::class.java)
            else {
                @Suppress("DEPRECATION")
                intent.getParcelableExtra(Intent.EXTRA_KEY_EVENT)
            }
        } catch (e: Exception) { null }
    }

    private fun isOneTouchKey(code: Int): Boolean {
        return code == KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE || code == KeyEvent.KEYCODE_MEDIA_PLAY ||
            code == KeyEvent.KEYCODE_MEDIA_PAUSE || code == KeyEvent.KEYCODE_HEADSETHOOK ||
            code == KeyEvent.KEYCODE_MEDIA_NEXT || code == KeyEvent.KEYCODE_MEDIA_PREVIOUS ||
            /* v332 👆 되감기(89)·빨리감기(90) — 이어폰 양쪽 터치·길게 누르기 신호 */
            code == KeyEvent.KEYCODE_MEDIA_REWIND || code == KeyEvent.KEYCODE_MEDIA_FAST_FORWARD
    }

    override fun onDestroy() {
        running = false
        stopMediaSession()
        releaseWakeLock()
        Log.i(TAG, "이어폰 모드 포그라운드 서비스 종료")
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null
}
