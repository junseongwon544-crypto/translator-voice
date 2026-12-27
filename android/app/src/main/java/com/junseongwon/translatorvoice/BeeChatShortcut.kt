package com.junseongwon.translatorvoice

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.util.Log
import androidx.core.content.pm.ShortcutInfoCompat
import androidx.core.content.pm.ShortcutManagerCompat
import androidx.core.graphics.drawable.IconCompat

/**
 * 챕터 3 🐝 BeeChat — 홈 화면 바로가기 아이콘 (초안 · v343 적용용)
 *
 *  · 페이지: window.AndroidNative.pinMessengerShortcut()  →  AndroidBridge.pinMessengerShortcut()
 *  · 반환: "ok" | "already_pinned" | "unsupported" | "failed"
 *      - "ok" : 홈 화면 추가 요청을 런처에 보냈음 (실제 추가는 사용자가 런처 확인 창을 눌러야 완료)
 *      - "unsupported" : Android 8.0 미만 또는 런처가 바로가기 고정을 지원하지 않음
 *      - "failed" : 예외
 *  · 바로가기를 누르면 junebee://beechat?pin=1 로 MainActivity 가 열리고
 *    (매니페스트 intent-filter host="beechat"), MainActivity.onNewIntent → messengerShortcutFromIntent()
 *    → window.jb342OpenBeeChatFromShortcut() 가 호출되어 BeeChat 화면이 바로 뜬다.
 *  · 기존 v280 SOS 바로가기(pinSosShortcut)와 같은 패턴이지만, 이쪽은 androidx ShortcutManagerCompat 을 쓴다.
 */
object BeeChatShortcut {
    private const val TAG = "BeeChatShortcut"

    const val EXTRA_MESSENGER_SHORTCUT = "jb_beechat_shortcut"
    const val SHORTCUT_ID = "jb343_beechat_shortcut"
    const val SHORTCUT_URI = "junebee://beechat?pin=1"

    fun requestPin(activity: Activity): String {
        return try {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return "unsupported"
            if (!ShortcutManagerCompat.isRequestPinShortcutSupported(activity)) return "unsupported"

            // v372: 이미 홈 화면에 고정돼 있으면 중복으로 만들지 않고 "already_pinned" 를 돌려준다
            try {
                val sm = activity.getSystemService(android.content.Context.SHORTCUT_SERVICE) as? android.content.pm.ShortcutManager
                if (sm != null && sm.pinnedShortcuts.any { it.id == SHORTCUT_ID }) {
                    Log.i(TAG, "pinMessengerShortcut → already_pinned")
                    return "already_pinned"
                }
            } catch (t: Throwable) { Log.w(TAG, "pinnedShortcuts 확인 실패: ${t.message}") }

            val intent = Intent(Intent.ACTION_VIEW, Uri.parse(SHORTCUT_URI)).apply {
                setClass(activity, MainActivity::class.java)
                addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP)
                putExtra(EXTRA_MESSENGER_SHORTCUT, true)
            }
            // v375: 홈 화면 바로가기 전용 아이콘 (노랑 #FFC933 바탕 + 짙은 네이비 말풍선 속 꿀벌 · 준 확정 1번 시안)
            //   — 앱 본체 아이콘(ic_launcher)은 그대로 두고 바로가기만 ic_beechat_shortcut 으로 구분한다.
            val icon = try {
                IconCompat.createWithResource(activity, R.mipmap.ic_beechat_shortcut)
            } catch (t: Throwable) {
                try { IconCompat.createWithResource(activity, R.mipmap.ic_launcher) } catch (t2: Throwable) { null }
            }
            val builder = ShortcutInfoCompat.Builder(activity, SHORTCUT_ID)
                .setShortLabel("BeeChat")
                .setLongLabel("BeeChat · 비챗")
                .setIntent(intent)
            if (icon != null) builder.setIcon(icon)
            val info = builder.build()

            // 콜백(PendingIntent)은 null — 런처가 바로 추가해 주는 기기(삼성 등)는 확인 창 없이 추가될 수 있다.
            val ok = ShortcutManagerCompat.requestPinShortcut(activity, info, null)
            Log.i(TAG, "pinMessengerShortcut → $ok")
            if (ok) "ok" else "failed"
        } catch (t: Throwable) {
            Log.w(TAG, "pinMessengerShortcut 실패: ${t.message}")
            "failed"
        }
    }

    /** MainActivity.onNewIntent/onCreate 에서: 이 인텐트가 BeeChat 바로가기·딥링크인가? */
    fun isFromShortcut(intent: Intent?): Boolean {
        if (intent == null) return false
        return try {
            val d = intent.data
            (d != null && d.scheme == "junebee" && d.host == "beechat") ||
                intent.getBooleanExtra(EXTRA_MESSENGER_SHORTCUT, false)
        } catch (t: Throwable) { false }
    }

    /** 바로가기·알림으로 열렸을 때 페이지에 넘길 쿼리 — 예: "open=chat&from=..." (없으면 "") */
    fun queryOf(intent: Intent?): String {
        return try { intent?.data?.query ?: "" } catch (t: Throwable) { "" }
    }
}
