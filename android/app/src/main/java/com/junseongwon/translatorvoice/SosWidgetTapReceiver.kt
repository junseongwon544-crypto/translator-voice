package com.junseongwon.translatorvoice

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.widget.Toast

/**
 * v355 🚨 가족 SOS 위젯 — 「2초 안에 두 번 누르기」(confirm2tap) 모드의 탭 처리.
 *  · 첫 탭: 시각을 기록하고 위젯을 「한 번 더 누르세요!」 상태로 그린다 (발신 안 함)
 *  · 2초 안에 두 번째 탭: 기록을 지우고 ACTION_DIAL(전화 걸기 화면)을 연다 — CALL_PHONE 권한 없음
 *  · 2초가 지나면 첫 탭 기록을 지우고 원래 상태로 되돌린다
 */
class SosWidgetTapReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent?) {
        try {
            if (intent == null || intent.action != SosWidgetProvider.ACTION_SOS_TAP) return
            val widgetId = intent.getIntExtra(SosWidgetProvider.EXTRA_WIDGET_ID, -1)
            val contact = intent.getIntExtra(SosWidgetProvider.EXTRA_CONTACT, 0)
            val number = SosWidgetProvider.sanitize(intent.getStringExtra(SosWidgetProvider.EXTRA_NUMBER))
            if (number.isEmpty() || SosWidgetProvider.isBlockedEmergency(number)) return
            val now = SystemClock.elapsedRealtime()
            val prev = SosWidgetProvider.firstTapAt(context, widgetId, contact)
            if (prev > 0L && (now - prev) < 2000L) {
                SosWidgetProvider.clearFirstTap(context, widgetId, contact)
                SosWidgetProvider.updateWidget(context, widgetId)
                try {
                    val dial = Intent(Intent.ACTION_DIAL, android.net.Uri.parse("tel:$number")).apply {
                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    }
                    context.startActivity(dial)
                } catch (_: Throwable) {
                }
                return
            }
            SosWidgetProvider.setFirstTap(context, widgetId, contact, now)
            SosWidgetProvider.updateWidget(context, widgetId)
            try {
                Toast.makeText(context, context.getString(R.string.widget_family_sos_confirm_hint), Toast.LENGTH_SHORT).show()
            } catch (_: Throwable) {
            }
            val h = Handler(Looper.getMainLooper())
            h.postDelayed({
                try {
                    val t = SosWidgetProvider.firstTapAt(context, widgetId, contact)
                    if (t == now) {
                        SosWidgetProvider.clearFirstTap(context, widgetId, contact)
                        SosWidgetProvider.updateWidget(context, widgetId)
                    }
                } catch (_: Throwable) {
                }
            }, 2100L)
        } catch (_: Throwable) {
        }
    }
}
