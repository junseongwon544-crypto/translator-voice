package com.junseongwon.translatorvoice

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.util.Log

/**
 * v311 🫧 플로팅 대기 아이콘 자동 복구 수신기
 *   · 앱 업데이트(ACTION_MY_PACKAGE_REPLACED) · 재부팅(ACTION_BOOT_COMPLETED) 뒤에
 *     사용자가 켜 둔 상태(pref = floating_bubble_enabled, v357 기본 false)이고
 *     '다른 앱 위에 표시'(SYSTEM_ALERT_WINDOW) 권한이 있으면 서비스를 다시 시작한다.
 *   · 권한이 없으면 아무 것도 하지 않는다 — 다음에 앱을 열 때(onResume → syncFloatingBubble)나
 *     설정 버튼에서 권한을 허용한 뒤 돌아올 때 자동으로 켜진다.
 *   · 백그라운드 FGS 시작이 막힌 OS 버전에서는 조용히 넘어가고, 앱을 열 때 onResume 이 복구한다.
 */
class FloatingBubbleRestoreReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context?, intent: Intent?) {
        val ctx = context ?: return
        try {
            val action = intent?.action ?: ""
            if (action != Intent.ACTION_MY_PACKAGE_REPLACED && action != Intent.ACTION_BOOT_COMPLETED) return
            val prefs = ctx.getSharedPreferences("jb_ai_prefs", Context.MODE_PRIVATE)
            val want = prefs.getBoolean("floating_bubble_enabled", false)   // v357: 기본 꺼짐
            if (!want) return
            if (!FloatingBubbleService.canDraw(ctx)) return
            FloatingBubbleService.dismissedForSession = false
            FloatingBubbleService.start(ctx)
        } catch (t: Throwable) {
            Log.w("JuneBee", "v311 FloatingBubbleRestoreReceiver 실패: ${t.message}")
        }
    }
}
