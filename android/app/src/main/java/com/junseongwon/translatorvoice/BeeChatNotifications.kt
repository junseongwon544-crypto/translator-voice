package com.junseongwon.translatorvoice

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.media.AudioAttributes
import android.media.MediaPlayer
import android.net.Uri
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

/**
 * 챕터 3 🐝 BeeChat — 알림 채널 3종 + 메시지/수신전화 알림 (초안 · v343 적용용)
 *
 *  · v375: 알림음 2종 선택 — '비챗~'(기본 · beechat_v3_clean.mp3 = v6 128k CBR 0.84s) / '왔어!'(beechat_v3_wasseo.mp3)
 *    · 소리 채널 2개: beechat_sound_v4(비챗~) · beechat_sound_v4_wasseo(왔어!)
 *    · 예전 '비 챗!'(beechat_notif.mp3 · beechat_sound_v2)은 완전히 제거
 *  · 채널 ID: beechat_sound_v3 / beechat_sound_v3_wasseo (소리+진동) / beechat_vibrate(진동만) / beechat_silent(무음)
 *    - v364: Android 는 알림 채널을 처음 만든 순간의 소리를 고정한다 → 예전 기본음으로 만들어진 폰에서도
 *      v364: 소리 채널 ID 를 beechat_sound → beechat_sound_v2 로 올렸다 (v374 에서 v3 로 다시 올림)
 *      (구 beechat_sound 는 더 이상 쓰지 않고 조용히 삭제한다)
 *  · 소리: res/raw/beechat_v3_clean.mp3 ('비챗~' 0.64초 · 기본) · res/raw/beechat_v3_wasseo.mp3 ('왔어!' 0.84초)
 *    - NotificationChannel 은 처음 만든 순간의 소리·진동을 고정한다 → 반드시 처음부터 이 설정으로 만든다.
 *      소리를 바꿀 일이 생기면 새 ID(beechat_sound_v2)를 만들어 새 채널을 추가한다.
 *  · 사용자 모드 선택은 SharedPreferences("jb_beechat_prefs").notif_mode = sound | vibrate | silent (기본 sound)
 *    - JS: window.AndroidNative.beechatNotifMode() / beechatSetNotifMode("vibrate")
 *    - 웹(localStorage)과 맞추려면 js/v342-beechat-native-bridge.js 의 jb342SyncNotifMode() 가 동기화한다.
 */
object BeeChatNotifications {
    private const val TAG = "BeeChatNotif"

    /* v375: 채널 v4 — 알림음 2종(비챗~ v6 128k CBR 기본 · 왔어!) · 예전 v1/v2/v3 채널은 조용히 삭제 */
    const val CH_SOUND = "beechat_sound_v4"
    const val CH_SOUND_WASSEO = "beechat_sound_v4_wasseo"
    const val CH_SOUND_V3_LEGACY = "beechat_sound_v3"
    const val CH_SOUND_V3_WASSEO_LEGACY = "beechat_sound_v3_wasseo"
    const val CH_SOUND_V2_LEGACY = "beechat_sound_v2"
    const val CH_SOUND_LEGACY = "beechat_sound"
    const val CH_VIBRATE = "beechat_vibrate"
    const val CH_SILENT = "beechat_silent"

    const val MODE_SOUND = "sound"
    const val MODE_VIBRATE = "vibrate"
    const val MODE_SILENT = "silent"
    const val SOUND_CLEAN = "clean"      /* 비챗~ (기본) */
    const val SOUND_WASSEO = "wasseo"    /* 왔어! */

    private const val PREFS = "jb_beechat_prefs"
    private const val KEY_MODE = "notif_mode"
    private const val KEY_SOUND_VARIANT = "notif_sound"
    /* v366 (#29): 전체 알림 ON/OFF — 꺼 두면 새 메시지·수신전화 알림을 아예 띄우지 않는다 */
    private const val KEY_ALL_NOTIFY = "all_notify_enabled"
    private val VIBRATION = longArrayOf(0, 350, 200, 350)

    /** 알림을 눌렀을 때 MainActivity 가 여는 딥링크 (매니페스트 junebee://beechat intent-filter 와 짝) */
    const val DEEPLINK_BEECHAT = "junebee://beechat"

    /** Intent extras — MainActivity.beechat-patches.md 의 messengerShortcutFromIntent() 와 같은 이름 */
    const val EXTRA_BEECHAT_OPEN = "jb_beechat_open"      // "chat" | "call"
    const val EXTRA_CALL_ID = "jb_beechat_call_id"

    // ─────────────────────────────────────────────────────────────
    //  사용자 모드 (소리/진동/무음)
    // ─────────────────────────────────────────────────────────────
    private fun prefs(ctx: Context) = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun mode(ctx: Context): String {
        val m = try { prefs(ctx).getString(KEY_MODE, MODE_SOUND) } catch (t: Throwable) { MODE_SOUND }
        return if (m == MODE_VIBRATE || m == MODE_SILENT) m else MODE_SOUND
    }

    fun setMode(ctx: Context, mode: String): String {
        val m = if (mode == MODE_VIBRATE || mode == MODE_SILENT) mode else MODE_SOUND
        try { prefs(ctx).edit().putString(KEY_MODE, m).apply() } catch (t: Throwable) { }
        return m
    }

    fun allEnabled(ctx: Context): Boolean {
        return try { prefs(ctx).getBoolean(KEY_ALL_NOTIFY, true) } catch (t: Throwable) { true }
    }

    fun setAllEnabled(ctx: Context, on: Boolean): Boolean {
        try { prefs(ctx).edit().putBoolean(KEY_ALL_NOTIFY, on).apply() } catch (t: Throwable) { }
        return on
    }

    /** v374: 알림음 선택 — "clean"(비챗~ 기본) | "wasseo"(왔어!) */
    fun soundVariant(ctx: Context): String {
        val v = try { prefs(ctx).getString(KEY_SOUND_VARIANT, SOUND_CLEAN) } catch (t: Throwable) { SOUND_CLEAN }
        return if (v == SOUND_WASSEO) SOUND_WASSEO else SOUND_CLEAN
    }

    fun setSoundVariant(ctx: Context, variant: String): String {
        val v = if (variant == SOUND_WASSEO || variant == "왔어" || variant == "왔어!") SOUND_WASSEO else SOUND_CLEAN
        try { prefs(ctx).edit().putString(KEY_SOUND_VARIANT, v).apply() } catch (t: Throwable) { }
        return v
    }

    fun soundResFor(variant: String): Int = if (variant == SOUND_WASSEO) R.raw.beechat_v3_wasseo else R.raw.beechat_v3_clean

    fun channelIdFor(mode: String, variant: String = SOUND_CLEAN): String = when (mode) {
        MODE_VIBRATE -> CH_VIBRATE
        MODE_SILENT -> CH_SILENT
        else -> if (variant == SOUND_WASSEO) CH_SOUND_WASSEO else CH_SOUND
    }

    fun soundUri(ctx: Context, variant: String): Uri =
        Uri.parse("android.resource://" + ctx.packageName + "/" + soundResFor(variant))

    // ─────────────────────────────────────────────────────────────
    //  채널 3종 생성 — MainActivity.onCreate() 끝에서 한 번 부른다 (idempotent)
    // ─────────────────────────────────────────────────────────────
    fun ensureChannels(ctx: Context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        try {
            val nm = ctx.getSystemService(NotificationManager::class.java) ?: return
            val audioAttr = AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_NOTIFICATION)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build()

            if (nm.getNotificationChannel(CH_SOUND) == null) {
                val ch = NotificationChannel(CH_SOUND, "BeeChat 메시지 (비챗~ · 소리 + 진동)", NotificationManager.IMPORTANCE_HIGH).apply {
                    description = "BeeChat 새 메시지 — 알림음 '비챗~' 과 진동"
                    enableVibration(true)
                    vibrationPattern = VIBRATION
                    enableLights(true)
                    lightColor = Color.parseColor("#FFC107")
                    lockscreenVisibility = android.app.Notification.VISIBILITY_PRIVATE
                    try { setSound(soundUri(ctx, SOUND_CLEAN), audioAttr) } catch (t: Throwable) { Log.w(TAG, "beechat_sound_v4 setSound 실패: ${t.message}") }
                }
                nm.createNotificationChannel(ch)
            }
            if (nm.getNotificationChannel(CH_SOUND_WASSEO) == null) {
                val ch = NotificationChannel(CH_SOUND_WASSEO, "BeeChat 메시지 (왔어! · 소리 + 진동)", NotificationManager.IMPORTANCE_HIGH).apply {
                    description = "BeeChat 새 메시지 — 알림음 '왔어!' 와 진동"
                    enableVibration(true)
                    vibrationPattern = VIBRATION
                    enableLights(true)
                    lightColor = Color.parseColor("#FFC107")
                    lockscreenVisibility = android.app.Notification.VISIBILITY_PRIVATE
                    try { setSound(soundUri(ctx, SOUND_WASSEO), audioAttr) } catch (t: Throwable) { Log.w(TAG, "beechat_sound_v4_wasseo setSound 실패: ${t.message}") }
                }
                nm.createNotificationChannel(ch)
            }

            /* v375: 구 채널(v1·v2·v3)은 더 이상 쓰지 않는다 — 조용히 삭제 */
            try {
                if (nm.getNotificationChannel(CH_SOUND_LEGACY) != null) nm.deleteNotificationChannel(CH_SOUND_LEGACY)
                if (nm.getNotificationChannel(CH_SOUND_V2_LEGACY) != null) nm.deleteNotificationChannel(CH_SOUND_V2_LEGACY)
                if (nm.getNotificationChannel(CH_SOUND_V3_LEGACY) != null) nm.deleteNotificationChannel(CH_SOUND_V3_LEGACY)
                if (nm.getNotificationChannel(CH_SOUND_V3_WASSEO_LEGACY) != null) nm.deleteNotificationChannel(CH_SOUND_V3_WASSEO_LEGACY)
            } catch (t: Throwable) { Log.w(TAG, "beechat_sound 구 채널 삭제 실패: ${t.message}") }

            if (nm.getNotificationChannel(CH_VIBRATE) == null) {
                val ch = NotificationChannel(CH_VIBRATE, "BeeChat 메시지 (진동만)", NotificationManager.IMPORTANCE_HIGH).apply {
                    description = "BeeChat 새 메시지 — 소리 없이 진동만"
                    setSound(null, null)
                    enableVibration(true)
                    vibrationPattern = VIBRATION
                    enableLights(true)
                    lightColor = Color.parseColor("#FFC107")
                    lockscreenVisibility = android.app.Notification.VISIBILITY_PRIVATE
                }
                nm.createNotificationChannel(ch)
            }

            if (nm.getNotificationChannel(CH_SILENT) == null) {
                val ch = NotificationChannel(CH_SILENT, "BeeChat 메시지 (무음)", NotificationManager.IMPORTANCE_LOW).apply {
                    description = "BeeChat 새 메시지 — 소리·진동 없이 알림 표시만"
                    setSound(null, null)
                    enableVibration(false)
                    enableLights(false)
                    lockscreenVisibility = android.app.Notification.VISIBILITY_PRIVATE
                }
                nm.createNotificationChannel(ch)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "ensureChannels 실패: ${t.message}")
        }
    }

    // ─────────────────────────────────────────────────────────────
    //  알림을 눌렀을 때 갈 곳 — junebee://beechat?open=chat&from=...
    // ─────────────────────────────────────────────────────────────
    private fun openIntent(ctx: Context, query: String, requestCode: Int): PendingIntent {
        val uri = Uri.parse(DEEPLINK_BEECHAT + (if (query.isNullOrEmpty()) "" else "?" + query))
        val i = Intent(Intent.ACTION_VIEW, uri).apply {
            setClass(ctx, MainActivity::class.java)
            addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
            putExtra(EXTRA_BEECHAT_OPEN, "chat")
        }
        return PendingIntent.getActivity(
            ctx, requestCode, i,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }

    private fun safeNotify(ctx: Context, id: Int, n: android.app.Notification) {
        try {
            if (Build.VERSION.SDK_INT >= 33 &&
                ctx.checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                Log.i(TAG, "POST_NOTIFICATIONS 권한 없음 — 알림 생략 (id=$id)")
                return
            }
            NotificationManagerCompat.from(ctx).notify(id, n)
        } catch (t: Throwable) {
            Log.w(TAG, "알림 실패: ${t.message}")
        }
    }

    // ─────────────────────────────────────────────────────────────
    //  새 메시지 알림
    // ─────────────────────────────────────────────────────────────
    fun showMessage(ctx: Context, title: String, body: String, msgId: String, fromName: String = ""): Boolean {
        return try {
            ensureChannels(ctx)
            if (!allEnabled(ctx)) return false   /* v366 (#29): 전체 알림 OFF */
            val mode = mode(ctx)
            val chId = channelIdFor(mode, soundVariant(ctx))
            val id = if (msgId.isNotBlank()) ("m:" + msgId).hashCode() else (System.currentTimeMillis() and 0x7fffffff).toInt()
            val q = "open=chat" + (if (fromName.isNotBlank()) "&from=" + Uri.encode(fromName) else "")
            val n = NotificationCompat.Builder(ctx, chId)
                .setSmallIcon(android.R.drawable.ic_dialog_email)
                .setContentTitle(title.ifBlank { "🐝 BeeChat" })
                .setContentText(body)
                .setStyle(NotificationCompat.BigTextStyle().bigText(body))
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .setCategory(NotificationCompat.CATEGORY_MESSAGE)
                .setAutoCancel(true)
                .setWhen(System.currentTimeMillis())
                .setContentIntent(openIntent(ctx, q, id))
                .build()
            safeNotify(ctx, id, n)
            true
        } catch (t: Throwable) {
            Log.w(TAG, "showMessage 실패: ${t.message}"); false
        }
    }

    // ─────────────────────────────────────────────────────────────
    //  수신 전화 (잠금 화면 위 전체 화면) — Android 14+ 는 canUseFullScreenIntent 확인 필요
    //    · 앱에서 Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT 로 안내하거나,
    //      없으면 heads-up 알림(수락/거절 버튼)만 뜬다.
    // ─────────────────────────────────────────────────────────────
    fun showIncomingCall(ctx: Context, callId: String, fromName: String): Boolean {
        return try {
            ensureChannels(ctx)
            if (!allEnabled(ctx)) return false   /* v366 (#29): 전체 알림 OFF */
            val mode = mode(ctx)
            // 통화 수신은 소리 채널을 재사용하면 "비 챗!" 이 울린다 → 통화는 시스템 알림음이 어울리지만
            // 3채널만 쓰기로 했으므로 우선 mode 에 맞는 채널을 그대로 쓴다(진동만/무음 선택 존중).
            val chId = channelIdFor(mode, soundVariant(ctx))
            val id = ("c:" + callId).hashCode()
            val fs = openIntent(ctx, "open=call&callId=" + Uri.encode(callId), id)
            val n = NotificationCompat.Builder(ctx, chId)
                .setSmallIcon(android.R.drawable.sym_action_call)
                .setContentTitle("📞 " + (if (fromName.isNotBlank()) fromName else "BeeChat 통화"))
                .setContentText("전화가 왔어요 · 눌러서 받기")
                .setPriority(NotificationCompat.PRIORITY_MAX)
                .setCategory(NotificationCompat.CATEGORY_CALL)
                .setOngoing(true)
                .setAutoCancel(true)
                .setFullScreenIntent(fs, true)
                .setContentIntent(fs)
                .build()
            safeNotify(ctx, id, n)
            true
        } catch (t: Throwable) {
            Log.w(TAG, "showIncomingCall 실패: ${t.message}"); false
        }
    }

    /** 테스트용 — JS AndroidNative.beechatTestNotification(mode?) */
    fun showTest(ctx: Context, mode: String = ""): Boolean {
        ensureChannels(ctx)
        val prev = mode(ctx)
        if (mode == MODE_SOUND || mode == MODE_VIBRATE || mode == MODE_SILENT) setMode(ctx, mode)
        val sv = if (soundVariant(ctx) == SOUND_WASSEO) "왔어!" else "비챗~"
        val ok = showMessage(ctx, "🐝 BeeChat", "알림음 테스트 · " + sv + " (" + mode(ctx) + ")", "test-" + System.currentTimeMillis())
        if (mode.isNotBlank()) setMode(ctx, prev)
        return ok
    }

    // ─────────────────────────────────────────────────────────────
    //  v369: 앱이 화면 앞에 있을 때(폴링·포그라운드 푸시로 새 쪽지 감지) 알림음·진동만
    //    · JS: AndroidBridge.beechatNotifyInApp(mode, title, body, msgId) ← jb342.notifyInApp
    //    · 시스템 알림은 띄우지 않고(앱 안 토스가 따로 있다) 선택한 알림음(비챗~/왔어!) 소리·진동만 낸다
    //    · 전체 알림 OFF · 모드(sound/vibrate/silent) 존중
    // ─────────────────────────────────────────────────────────────
    private var inAppPlayer: MediaPlayer? = null
    fun notifyInApp(ctx: Context, mode: String = "", title: String = "BeeChat", body: String = ""): Boolean {
        return try {
            if (!allEnabled(ctx)) return false
            val m = if (mode == MODE_SOUND || mode == MODE_VIBRATE || mode == MODE_SILENT) mode else mode(ctx)
            if (m == MODE_SILENT) return true
            if (m == MODE_SOUND) playNotifSound(ctx)
            vibrate(ctx, m == MODE_VIBRATE)
            true
        } catch (t: Throwable) {
            Log.w(TAG, "notifyInApp 실패: ${t.message}"); false
        }
    }
    private fun playNotifSound(ctx: Context) {
        try {
            inAppPlayer?.let { try { it.release() } catch (t: Throwable) { } }
            inAppPlayer = null
            val mp = MediaPlayer()
            val attrs = AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_NOTIFICATION)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build()
            mp.setAudioAttributes(attrs)
            val resId = soundResFor(soundVariant(ctx))
            val afd = ctx.resources.openRawResourceFd(resId)
            if (afd != null) {
                mp.setDataSource(afd.fileDescriptor, afd.startOffset, afd.length)
                afd.close()
                mp.setOnCompletionListener { p -> try { p.release() } catch (t: Throwable) { }; if (inAppPlayer === p) inAppPlayer = null }
                mp.prepare()
                mp.start()
                inAppPlayer = mp
            } else {
                /* 폴백: 리소스 fd 를 못 열면 기본 재생기 */
                val mp2 = MediaPlayer.create(ctx, resId)
                mp2?.start()
                inAppPlayer = mp2
            }
        } catch (t: Throwable) {
            Log.w(TAG, "알림음 재생 실패: ${t.message}")
            try { val mp3 = MediaPlayer.create(ctx, soundResFor(soundVariant(ctx))); mp3?.start(); inAppPlayer = mp3 } catch (t2: Throwable) { }
        }
    }
    private fun vibrate(ctx: Context, strong: Boolean) {
        try {
            val vib: Vibrator? = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                (ctx.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager)?.defaultVibrator
            } else {
                @Suppress("DEPRECATION") (ctx.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator)
            }
            if (vib == null || !vib.hasVibrator()) return
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                val pat = if (strong) VIBRATION else longArrayOf(0, 120, 80, 120)
                vib.vibrate(VibrationEffect.createWaveform(pat, -1))
            } else {
                @Suppress("DEPRECATION") vib.vibrate(if (strong) 350 else 120)
            }
        } catch (t: Throwable) { Log.w(TAG, "진동 실패: ${t.message}") }
    }

    /** Android 14+ 전체 화면 수신 알림 권한이 있는지 */
    fun canUseFullScreenIntent(ctx: Context): Boolean {
        return try {
            if (Build.VERSION.SDK_INT >= 34) {
                val nm = ctx.getSystemService(NotificationManager::class.java)
                nm != null && nm.canUseFullScreenIntent()
            } else true
        } catch (t: Throwable) { true }
    }
}
