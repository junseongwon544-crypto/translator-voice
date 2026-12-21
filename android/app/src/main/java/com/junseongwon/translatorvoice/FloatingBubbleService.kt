package com.junseongwon.translatorvoice

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.provider.Settings
import android.util.Log
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.WindowManager
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

/**
 * v171 🫧 플로팅 대기 아이콘 — 다른 앱 · 홈 화면 위에 작고 둥근 June bee 벌 아이콘이 떠다닌다.
 *
 *  · 드래그해서 화면 어디든 이동 (터치 지점을 따라온다)
 *  · 화면 밖(가장자리 바깥 임계값 초과)으로 끌어 빼거나, 아래 닫기 영역에 놓으면 서비스 종료
 *  · 톡 누르면 MainActivity 가 바로 앞으로 열린다 (다른 앱을 쓰다가도 한 번에 복귀)
 *  · 알림 채널 + 포그라운드 서비스(FOREGROUND_SERVICE_SPECIAL_USE) 로 떠 있는다
 *
 *  v178
 *   · 아이콘 안에 PRO 배지를 넣었다 (유료 기능 표시)
 *   · 꾹 누르고 있으면(0.55초) '끄기 / 취소' 작은 확인 창이 뜬다
 *   · 기본값은 켜짐 (MainActivity 의 syncFloatingBubble 이 처음부터 띄운다)
 *
 *  v184 — 꾹 눌러 끄기는 '이번만'이다
 *   · 예전에는 끄면 설정 값(floating_bubble_enabled)을 false 로 저장해 앱을 다시 열어도 안 떴다
 *   · 이제는 저장 값을 건드리지 않고 이번 서비스 세션만 끝낸다(stopSelf) → 앱을 완전히 끄고 다시 열면
 *     기본값대로 다시 떠서, 잠깐 성가실 때만 꺼 두고 쓸 수 있다
 *   · 완전히 끄는 것은 헤더 🐝 PRO 버튼이나 ⚙️ 설정의 🫧 플로팅 대기 아이콘 (JsBridge setFloatingBubbleEnabled)
 *
 *  켜고 끄는 것은 설정 화면 · 헤더의 🐝 PRO 버튼 (JsBridge setFloatingBubbleEnabled).
 */
class FloatingBubbleService : Service() {

    companion object {
        private const val TAG = "FloatingBubble"
        const val CHANNEL_ID = "june_bee_bubble"
        const val NOTIF_ID = 71071
        const val ACTION_STOP = "com.junseongwon.translatorvoice.STOP_FLOATING_BUBBLE"
        /* v282: 🐝 PRO 플로팅 배지는 '다른 앱 위에 뜨는 아이콘'이라 앱 화면(팝업 .procard 포함) 위에 겹치면 안 된다.
           · 앱이 화면 앞에 있는 동안(onResume)에는 숨기고, 다른 앱으로 나가면(onPause) 다시 보여 준다.
           · 기존에는 TYPE_APPLICATION_OVERLAY 창이 앱 안 팝업 위에도 그대로 떠서 노란 꿀벌 PRO 배지가
             여행 사진 일기 카드의 설명 문구를 가렸다 (준 신고 2026-12-20 스크린샷). */
        @Volatile
        var appInForeground: Boolean = false
            private set

        @Volatile
        private var serviceRef: FloatingBubbleService? = null

        /** MainActivity 의 onResume(true) / onPause(false) 에서 불러 아이콘 표시를 맞춘다. */
        fun notifyAppForeground(ctx: Context, foreground: Boolean) {
            appInForeground = foreground
            val svc = serviceRef ?: return
            try {
                svc.mainHandler.post { svc.applyVisibility() }
            } catch (e: Exception) {
                Log.w(TAG, "notifyAppForeground: ${e.message}")
            }
        }

        @Volatile
        var running: Boolean = false
            private set

        /** v311: 서비스가 실제로 살아 있는지 (running 플래그 + 서비스 객체 모두) */
        fun isAlive(): Boolean {
            return running && serviceRef != null
        }

        /**
         * v185: 사용자가 아이콘을 '이번만' 껐다는 표시 (프로세스 안에서만 산다).
         *   · 꾹 눌러 끄기 · 화면 밖으로 끌어 빼기 · 닫기 영역에 놓기 → true
         *   · MainActivity.syncFloatingBubble 은 이 값이 true 면 다시 띄우지 않는다
         *     (예전에는 화면을 옮겼다 돌아오면 설정 값이 켜져 있어 아이콘이 되살아났다)
         *   · 앱에서 🫧 플로팅 대기 아이콘을 직접 켤 때(setFloatingBubbleEnabled(true))만 false 로 되돌린다
         */
        @Volatile
        var dismissedForSession: Boolean = false

        fun canDraw(ctx: Context): Boolean {
            return try {
                Build.VERSION.SDK_INT < Build.VERSION_CODES.M || Settings.canDrawOverlays(ctx)
            } catch (e: Exception) {
                false
            }
        }

        fun start(ctx: Context): Boolean {
            if (!canDraw(ctx)) return false
            return try {
                val i = Intent(ctx, FloatingBubbleService::class.java)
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
                ctx.stopService(Intent(ctx, FloatingBubbleService::class.java))
            } catch (e: Exception) {
                Log.w(TAG, "stop 실패: ${e.message}")
            }
        }
    }

    private var wm: WindowManager? = null
    private val mainHandler = Handler(Looper.getMainLooper())
    private var bubble: View? = null
    private var bubbleVisible = false
    private var closeZone: View? = null
    private var closeLabel: TextView? = null
    private var params: WindowManager.LayoutParams? = null
    private var closeParams: WindowManager.LayoutParams? = null

    private var dragging = false
    private var moved = false
    private var downRawX = 0f
    private var downRawY = 0f
    private var startX = 0
    private var startY = 0
    private var touchSlop = 0f
    private var screenW = 0
    private var screenH = 0
    private var closeLeft = 0
    private var closeRight = 0
    private var closeTop = 0
    private var closeBottom = 0
    private var closeVisible = false

    // v178: 꾹 누르기(롱프레스) 끄기
    private var longPressed = false
    private var longRunnable: Runnable? = null
    private var offPopup: View? = null
    private var offParams: WindowManager.LayoutParams? = null
    private var offVisible = false

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        serviceRef = this
        running = true
        startForegroundCompat()
        createBubble()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        if (serviceRef === this) serviceRef = null
        running = false
        try {
            removeViews()
        } catch (e: Exception) {
            Log.w(TAG, "removeViews: ${e.message}")
        }
        try {
            stopForeground(true)
        } catch (e: Exception) {
            // 무시
        }
        super.onDestroy()
    }

    // ------------------------------------------------------------------ 알림 · 포그라운드
    private fun makeChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            try {
                val nm = getSystemService(NotificationManager::class.java)
                if (nm != null && nm.getNotificationChannel(CHANNEL_ID) == null) {
                    val ch = NotificationChannel(CHANNEL_ID, "June bee 플로팅 아이콘", NotificationManager.IMPORTANCE_LOW)
                    ch.description = "다른 앱 위에 뜨는 June bee 대기 아이콘"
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
        val stopIntent = Intent(this, FloatingBubbleService::class.java).apply { action = ACTION_STOP }
        val stopPi = PendingIntent.getService(this, 1, stopIntent, pendingFlags())

        val b = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) Notification.Builder(this, CHANNEL_ID) else @Suppress("DEPRECATION") Notification.Builder(this)
        return b
            .setContentTitle("June bee 🐝")
            .setContentText("다른 앱 위에 떠 있어요 · 탭하면 June bee가 열려요")
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentIntent(pi)
            .addAction(0, "숨기기", stopPi)
            .setOngoing(true)
            .build()
    }

    private fun startForegroundCompat() {
        makeChannel()
        val n = buildNotification()
        if (Build.VERSION.SDK_INT >= 34) {
            try {
                startForeground(NOTIF_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
                return
            } catch (e: Exception) {
                Log.w(TAG, "startForeground specialUse: ${e.message}")
            }
        }
        try {
            startForeground(NOTIF_ID, n)
        } catch (e: Exception) {
            Log.w(TAG, "startForeground: ${e.message}")
            stopSelf()
        }
    }

    // ------------------------------------------------------------------ 뷰 만들기
    private fun dp(v: Int): Int = (v * resources.displayMetrics.density + 0.5f).toInt()

    // ------------------------------------------------------------------ v183 아이콘 자리 기억
    private fun floatPrefs() = getSharedPreferences("jb_float_prefs", Context.MODE_PRIVATE)
    private fun floatRemembered(axis: String): Int = try { floatPrefs().getInt(axis, Int.MIN_VALUE) } catch (e: Exception) { Int.MIN_VALUE }
    private fun floatSavePos(x: Int, y: Int) {
        try {
            floatPrefs().edit().putInt("x", x).putInt("y", y).apply()
        } catch (e: Exception) {
            // 무시
        }
    }
    /** 처음 띄울 때 — 화면 왼쪽 가장자리, 높이는 42% (헤더·번역 버튼 줄을 가리지 않는 자리) */
    private fun floatStartX(size: Int): Int {
        val saved = floatRemembered("x")
        if (saved == Int.MIN_VALUE) return dp(10)
        return saved.coerceIn(0, (screenW - size).coerceAtLeast(0))
    }
    private fun floatStartY(size: Int): Int {
        val saved = floatRemembered("y")
        if (saved == Int.MIN_VALUE) return (screenH * 0.42f).toInt().coerceIn(0, (screenH - size).coerceAtLeast(0))
        return saved.coerceIn(0, (screenH - size).coerceAtLeast(0))
    }

    private fun createBubble() {
        try {
            wm = getSystemService(Context.WINDOW_SERVICE) as WindowManager
            screenW = resources.displayMetrics.widthPixels
            screenH = resources.displayMetrics.heightPixels
            touchSlop = ViewConfiguration.get(this).scaledTouchSlop.toFloat()

            val size = dp(54)
            // v178: 🐝 + PRO 배지 — 둥근 노란 원 안에 벌, 오른쪽 아래에 작은 PRO
            val root = FrameLayout(this).apply {
                background = GradientDrawable().apply {
                    shape = GradientDrawable.OVAL
                    setColor(Color.parseColor("#FFD43B"))
                    setStroke(dp(2), Color.parseColor("#FFF7CC"))
                }
                elevation = dp(4).toFloat()
            }
            val bee = TextView(this).apply {
                text = "🐝"
                textSize = 24f
                gravity = Gravity.CENTER
                setTextColor(Color.parseColor("#3B2A00"))
                includeFontPadding = false
            }
            root.addView(bee, FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
            val pro = TextView(this).apply {
                text = "PRO"
                textSize = 7.5f
                gravity = Gravity.CENTER
                setTextColor(Color.WHITE)
                includeFontPadding = false
                setPadding(dp(3), dp(1), dp(3), dp(1))
                background = GradientDrawable().apply {
                    shape = GradientDrawable.RECTANGLE
                    cornerRadius = dp(6).toFloat()
                    setColor(Color.parseColor("#E8622A"))
                }
            }
            val proLp = FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT)
            proLp.gravity = Gravity.BOTTOM or Gravity.END
            proLp.setMargins(0, 0, dp(3), dp(4))
            root.addView(pro, proLp)

            val type = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
            } else {
                @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE
            }
            val p = WindowManager.LayoutParams(
                size, size, type,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
                PixelFormat.TRANSLUCENT
            )
            p.gravity = Gravity.TOP or Gravity.START
            // v183: 기본 자리를 맨 위 줄(헤더)에서 내린다 — 예전 dp(10)·dp(140) 은 번역기 첫 화면의
            //   📥 오프라인팩 버튼 위에 그대로 겹쳤다 (준 신고 2026-12-17: "프로 동그라미가 오프라인팩 위에 떠 있다").
            //   한 번 끌어다 놓으면 그 자리를 기억해 두었다가 그 자리에 다시 띄운다.
            p.x = floatStartX(size)
            p.y = floatStartY(size)
            params = p

            root.setOnTouchListener { _, ev -> onBubbleTouch(ev) }
            bubble = root
            bubbleVisible = false
            /* v282: 앱이 화면 앞에 있으면 보여 주지 않는다 — 다른 앱으로 나가면 showBubbleView() 가 띄운다 */
            applyVisibility()
        } catch (e: Exception) {
            Log.w(TAG, "createBubble: ${e.message}")
            stopSelf()
        }
    }

    /* ==== v282 🐝 PRO 배지가 앱 안 팝업(.procard) 글씨를 가리지 않게 앱 앞에 있을 때 숨김 ==== */
    private fun applyVisibility() {
        if (appInForeground) hideBubbleView() else showBubbleView()
    }

    private fun showBubbleView() {
        val root = bubble ?: return
        val p = params ?: return
        if (bubbleVisible) return
        try {
            wm?.addView(root, p)
            bubbleVisible = true
        } catch (e: Exception) {
            Log.w(TAG, "showBubbleView: ${e.message}")
        }
    }

    private fun hideBubbleView() {
        val root = bubble ?: return
        if (!bubbleVisible) return
        try {
            wm?.removeView(root)
        } catch (e: Exception) {
            Log.w(TAG, "hideBubbleView: ${e.message}")
        }
        bubbleVisible = false
        hideCloseZone()
        hideOffConfirm()
    }

    // ------------------------------------------------------------------ v178 꾹 누르면 끄기
    private fun scheduleLongPress() {
        cancelLongPress()
        longPressed = false
        val r = Runnable {
            if (!dragging) return@Runnable
            longPressed = true
            showOffConfirm()
        }
        longRunnable = r
        try {
            bubble?.postDelayed(r, 550)
        } catch (e: Exception) {
            longRunnable = null
        }
    }

    private fun cancelLongPress() {
        val r = longRunnable
        longRunnable = null
        if (r != null) {
            try { bubble?.removeCallbacks(r) } catch (e: Exception) { }
        }
    }

    /** 꾹 눌렀을 때 — 작은 '끄기 / 취소' 확인 창 (아이콘 바로 위) */
    private fun showOffConfirm() {
        if (offVisible) return
        try {
            val w = dp(168)
            val h = dp(86)
            val card = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                setPadding(dp(10), dp(8), dp(10), dp(10))
                background = GradientDrawable().apply {
                    shape = GradientDrawable.RECTANGLE
                    cornerRadius = dp(16).toFloat()
                    setColor(Color.parseColor("#F2111827"))
                    setStroke(dp(1), Color.parseColor("#80FFFFFF"))
                }
            }
            val label = TextView(this).apply {
                text = "🫧 끌까요?"
                textSize = 12f
                gravity = Gravity.CENTER
                setTextColor(Color.WHITE)
                includeFontPadding = false
                setPadding(0, 0, 0, dp(6))
            }
            card.addView(label, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT))
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER
            }
            val off = TextView(this).apply {
                text = "끄기"
                textSize = 13f
                gravity = Gravity.CENTER
                setTextColor(Color.WHITE)
                includeFontPadding = false
                setPadding(dp(10), dp(7), dp(10), dp(7))
                background = GradientDrawable().apply {
                    shape = GradientDrawable.RECTANGLE
                    cornerRadius = dp(11).toFloat()
                    setColor(Color.parseColor("#E8622A"))
                }
                setOnClickListener { turnOffFromBubble() }
            }
            val keep = TextView(this).apply {
                text = "취소"
                textSize = 13f
                gravity = Gravity.CENTER
                setTextColor(Color.WHITE)
                includeFontPadding = false
                setPadding(dp(10), dp(7), dp(10), dp(7))
                background = GradientDrawable().apply {
                    shape = GradientDrawable.RECTANGLE
                    cornerRadius = dp(11).toFloat()
                    setColor(Color.parseColor("#33FFFFFF"))
                }
                setOnClickListener { hideOffConfirm() }
            }
            val offLp = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
            offLp.setMargins(dp(2), 0, dp(4), 0)
            val keepLp = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
            keepLp.setMargins(dp(4), 0, dp(2), 0)
            row.addView(off, offLp)
            row.addView(keep, keepLp)
            card.addView(row, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT))

            val type = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
            } else {
                @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE
            }
            val op = WindowManager.LayoutParams(
                w, h, type,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
                PixelFormat.TRANSLUCENT
            )
            op.gravity = Gravity.TOP or Gravity.START
            val p = params
            if (p != null) {
                op.x = (p.x + dp(27) - w / 2).coerceIn(dp(4), (screenW - w - dp(4)).coerceAtLeast(dp(4)))
                op.y = (p.y - h - dp(8)).coerceAtLeast(dp(6))
            }
            offParams = op
            offPopup = card
            wm?.addView(card, op)
            offVisible = true
        } catch (e: Exception) {
            Log.w(TAG, "showOffConfirm: ${e.message}")
        }
    }

    private fun hideOffConfirm() {
        if (!offVisible) return
        try {
            if (offPopup != null) wm?.removeView(offPopup)
        } catch (e: Exception) {
            // 무시
        }
        offVisible = false
        offPopup = null
        offParams = null
    }

    /** 꾹 눌러 끄기 — v184: 이번 서비스 세션만 끝낸다 (설정 값은 그대로 true 로 둔다).
     *  그래서 앱을 완전히 종료했다 다시 실행하면 기본값대로 다시 뜨고, 완전히 끄려면
     *  헤더 🐝 PRO 버튼이나 ⚙️ 설정의 🫧 플로팅 대기 아이콘을 쓴다. */
    private fun turnOffFromBubble() {
        try {
            Toast.makeText(this, "🫧 이번만 껐어요 · 앱을 다시 열면 다시 떠요", Toast.LENGTH_SHORT).show()
        } catch (e: Exception) {
            // 무시
        }
        hideOffConfirm()
        dismissedForSession = true
        stopSelf()
    }

    private fun createCloseZone() {
        if (closeZone != null) return
        try {
            val w = dp(132)
            val h = dp(56)
            val fl = FrameLayout(this).apply {
                background = GradientDrawable().apply {
                    shape = GradientDrawable.RECTANGLE
                    cornerRadius = dp(28).toFloat()
                    setColor(Color.parseColor("#CC111827"))
                    setStroke(dp(1), Color.parseColor("#80FFFFFF"))
                }
            }
            val label = TextView(this).apply {
                text = "✕ 닫기"
                textSize = 14f
                gravity = Gravity.CENTER
                setTextColor(Color.WHITE)
                includeFontPadding = false
            }
            fl.addView(label, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
            val type = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
            } else {
                @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE
            }
            val cp = WindowManager.LayoutParams(
                w, h, type,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
                PixelFormat.TRANSLUCENT
            )
            cp.gravity = Gravity.TOP or Gravity.START
            cp.x = (screenW - w) / 2
            cp.y = screenH - h - dp(84)
            closeLeft = cp.x
            closeRight = cp.x + w
            closeTop = cp.y
            closeBottom = cp.y + h
            closeParams = cp
            closeLabel = label
            closeZone = fl
        } catch (e: Exception) {
            Log.w(TAG, "createCloseZone: ${e.message}")
        }
    }

    private fun showCloseZone() {
        try {
            if (closeZone == null) createCloseZone()
            val cz = closeZone ?: return
            val cp = closeParams ?: return
            if (!closeVisible) {
                wm?.addView(cz, cp)
                closeVisible = true
            }
        } catch (e: Exception) {
            Log.w(TAG, "showCloseZone: ${e.message}")
        }
    }

    private fun hideCloseZone() {
        try {
            if (closeVisible && closeZone != null) {
                wm?.removeView(closeZone)
            }
        } catch (e: Exception) {
            Log.w(TAG, "hideCloseZone: ${e.message}")
        }
        closeVisible = false
    }

    private fun highlightCloseZone(x: Float, y: Float) {
        val inside = x >= closeLeft && x <= closeRight && y >= closeTop && y <= closeBottom
        try {
            closeLabel?.text = if (inside) "놓으면 종료" else "✕ 닫기"
            closeLabel?.setTextColor(if (inside) Color.parseColor("#FDE68A") else Color.WHITE)
        } catch (e: Exception) {
            // 무시
        }
    }

    private fun onBubbleTouch(ev: MotionEvent): Boolean {
        val p = params ?: return false
        when (ev.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                dragging = true
                moved = false
                downRawX = ev.rawX
                downRawY = ev.rawY
                startX = p.x
                startY = p.y
                showCloseZone()
                scheduleLongPress()          // v178: 0.55초 꾹 누르면 끄기 확인
            }
            MotionEvent.ACTION_MOVE -> {
                if (!dragging) return true
                val dx = ev.rawX - downRawX
                val dy = ev.rawY - downRawY
                if (!moved && (Math.abs(dx) > touchSlop || Math.abs(dy) > touchSlop)) {
                    moved = true
                    cancelLongPress()        // v178: 움직이면 롱프레스가 아니다 (끄기 창도 닫는다)
                    hideOffConfirm()
                }
                if (moved) {
                    p.x = startX + dx.toInt()
                    p.y = startY + dy.toInt()
                    try {
                        wm?.updateViewLayout(bubble, p)
                    } catch (e: Exception) {
                        // 무시
                    }
                    highlightCloseZone(ev.rawX, ev.rawY)
                }
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                dragging = false
                cancelLongPress()
                val wasLong = longPressed
                longPressed = false
                val wasMoved = moved
                moved = false
                hideCloseZone()
                if (wasLong) return true          // v178: 꾹 누르기였으면 열지 않는다 (끄기 창이 떠 있다)
                if (wasMoved) {
                    val bw = bubble?.width ?: dp(54)
                    val bh = bubble?.height ?: dp(54)
                    val cx = p.x + bw / 2f
                    val cy = p.y + bh / 2f
                    val margin = dp(8)
                    val out = cx < -margin || cx > screenW + margin || cy < -margin || cy > screenH + margin
                    val dropInsideClose = ev.rawX >= closeLeft && ev.rawX <= closeRight && ev.rawY >= closeTop && ev.rawY <= closeBottom
                    if (out || dropInsideClose) {
                        dismissedForSession = true
                        stopSelf()
                        return true
                    }
                    floatSavePos(p.x, p.y)      // v183: 놓은 자리를 기억해 다음에도 그 자리에
                } else if (ev.actionMasked == MotionEvent.ACTION_UP) {
                    openMain()
                    return true
                }
            }
        }
        return true
    }

    private fun openMain() {
        try {
            val i = Intent(this, MainActivity::class.java).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)
            }
            startActivity(i)
        } catch (e: Exception) {
            Log.w(TAG, "openMain: ${e.message}")
        }
    }

    private fun removeViews() {
        cancelLongPress()
        hideOffConfirm()
        try {
            if (closeVisible && closeZone != null) wm?.removeView(closeZone)
        } catch (e: Exception) {
            // 무시
        }
        closeVisible = false
        try {
            if (bubbleVisible && bubble != null) wm?.removeView(bubble)
        } catch (e: Exception) {
            // 무시
        }
        bubbleVisible = false
        bubble = null
        closeZone = null
    }
}
