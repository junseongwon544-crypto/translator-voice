package com.junseongwon.translatorvoice

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.SystemClock
import android.view.View
import android.widget.RemoteViews
import org.json.JSONObject

/**
 * v355 🚨 가족 SOS 홈 화면 위젯 (기본 2×2 · 가로/세로 리사이즈 가능)
 *
 *  · 고대비 빨간 SOS 카드 + 가족·지인 이름·전화 버튼 (최대 2명)
 *  · 가족·지인 번호 전용 — 119·112·911 등 공공 긴급번호는 기본값·예시·저장 모두 차단 (SosWidgetProvider.isBlockedEmergency)
 *  · 기본 동작은 ACTION_DIAL (전화 걸기 화면만 연다 · CALL_PHONE 권한 없음 · Play 심사 안전)
 *  · 설정에서 「2초 안에 두 번 누르기」(confirm2tap)를 켜면 첫 탭은 안내만 하고
 *    2초 안에 두 번째 탭을 눌렀을 때만 ACTION_DIAL 을 연다 (오터치 방지 — SosWidgetTapReceiver)
 *  · 번호가 비어 있으면 탭해도 발신하지 않고 앱의 ⚙️ 설정 → 🚨 가족 SOS 위젯 칸을 연다
 *  · 저장: SharedPreferences(jb_sos_widget_prefs) ← MainActivity JsBridge.setSosWidget (modules/v355-sos-widget.js)
 */
class SosWidgetProvider : AppWidgetProvider() {

    companion object {
        const val PREFS = "jb_sos_widget_prefs"
        const val KEY_NAME1 = "name1"
        const val KEY_NUM1 = "num1"
        const val KEY_NAME2 = "name2"
        const val KEY_NUM2 = "num2"
        const val KEY_CONFIRM = "confirm2tap"

        /** 번호가 비었을 때 위젯 탭 → MainActivity(EXTRA_WIDGET_ACTION) → window.jbWidgetAction('soswidget') */
        const val WIDGET_ACTION_SOS_SETTINGS = "soswidget"

        /** 2회 탭 확인 모드에서 첫 탭을 받는 브로드캐스트 */
        const val ACTION_SOS_TAP = "com.junseongwon.translatorvoice.action.SOS_WIDGET_TAP"
        const val EXTRA_WIDGET_ID = "sos_widget_id"
        const val EXTRA_CONTACT = "sos_contact"

        private const val REQ_SETTINGS = 0x3550
        private const val REQ_C1_DIAL = 0x3551
        private const val REQ_C2_DIAL = 0x3552
        private const val REQ_C1_TAP = 0x3553
        private const val REQ_C2_TAP = 0x3554
        private const val CONFIRM_WINDOW_MS = 2000L

        /** 공공 긴급·신고 단축번호 — 저장·발신하지 않는다 (가족·지인 번호 전용). */
        private val BLOCKED_EMERGENCY_SHORTCODES = setOf(
            "110", "112", "113", "117", "118", "119", "122", "125", "129", "911", "1339"
        )

        fun prefs(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

        /** 전화 걸기용 숫자만 남긴다. 맨 앞 '+' 하나는 유지(국제번호). */
        fun sanitize(raw: String?): String {
            val s = raw?.trim().orEmpty()
            val out = StringBuilder()
            s.forEachIndexed { i, c ->
                if (c.isDigit()) out.append(c)
                else if (c == '+' && i == 0) out.append('+')
            }
            return out.toString()
        }

        /** 119·112·911 같은 공공 긴급 단축번호인지. '+82 119' 처럼 국가번호가 붙은 형태는 막지 않는다. */
        fun isBlockedEmergency(raw: String?): Boolean {
            val s = raw?.trim().orEmpty()
            if (s.startsWith("+")) return false
            val digits = s.filter { it.isDigit() }
            if (digits.isEmpty()) return false
            return digits in BLOCKED_EMERGENCY_SHORTCODES
        }

        /** 화면 표시용: 010 번호는 010-1234-5678 모양으로 보여 준다. */
        fun pretty(s: String?): String {
            val x = sanitize(s)
            if (x.isEmpty()) return ""
            if (x.startsWith("+")) return x
            val d = x.filter { it.isDigit() }
            return when {
                d.length == 11 && d.startsWith("01") -> "${d.substring(0, 3)}-${d.substring(3, 7)}-${d.substring(7)}"
                d.length == 10 && d.startsWith("01") -> "${d.substring(0, 3)}-${d.substring(3, 6)}-${d.substring(6)}"
                d.length == 10 && d.startsWith("02") -> "${d.substring(0, 2)}-${d.substring(2, 6)}-${d.substring(6)}"
                d.length == 9 && d.startsWith("02") -> "${d.substring(0, 2)}-${d.substring(2, 5)}-${d.substring(5)}"
                d.length in 9..10 && d.startsWith("0") ->
                    "${d.substring(0, 3)}-${d.substring(3, d.length - 4)}-${d.substring(d.length - 4)}"
                else -> x
            }
        }

        fun name1(context: Context): String = prefs(context).getString(KEY_NAME1, "").orEmpty()
        fun num1(context: Context): String = sanitize(prefs(context).getString(KEY_NUM1, ""))
        fun name2(context: Context): String = prefs(context).getString(KEY_NAME2, "").orEmpty()
        fun num2(context: Context): String = sanitize(prefs(context).getString(KEY_NUM2, ""))
        fun confirm2tap(context: Context): Boolean = prefs(context).getBoolean(KEY_CONFIRM, false)

        /** JS(AndroidBridge.setSosWidget) 가 부른다. 차단 번호면 저장하지 않고 "blocked" 를 돌려준다. */
        fun save(context: Context, nameA: String?, numA: String?, nameB: String?, numB: String?, confirm2tap: Boolean): String {
            if (isBlockedEmergency(numA) || isBlockedEmergency(numB)) return "blocked"
            val p1 = sanitize(numA)
            val p2 = sanitize(numB)
            val n1 = (nameA ?: "").trim()
            val n2 = (nameB ?: "").trim()
            prefs(context).edit()
                .putString(KEY_NAME1, n1)
                .putString(KEY_NUM1, p1)
                .putString(KEY_NAME2, if (p2.isEmpty()) "" else n2)
                .putString(KEY_NUM2, p2)
                .putBoolean(KEY_CONFIRM, confirm2tap)
                .apply()
            updateAll(context)
            return "ok"
        }

        /** JS 가 설정 화면을 열 때 읽는 값 (JSON). */
        fun contactsJson(context: Context): String {
            val o = JSONObject()
            try {
                o.put("name1", name1(context))
                o.put("num1", num1(context))
                o.put("name2", name2(context))
                o.put("num2", num2(context))
                o.put("confirm2tap", confirm2tap(context))
                o.put("widgetCount", widgetCount(context))
                return o.toString()
            } catch (_: Throwable) {
                return ""
            }
        }

        fun widgetIds(context: Context): IntArray {
            return try {
                val mgr = AppWidgetManager.getInstance(context) ?: return IntArray(0)
                mgr.getAppWidgetIds(ComponentName(context, SosWidgetProvider::class.java)) ?: IntArray(0)
            } catch (_: Throwable) {
                IntArray(0)
            }
        }

        fun widgetCount(context: Context): Int = widgetIds(context).size

        fun updateAll(context: Context) {
            val mgr = AppWidgetManager.getInstance(context) ?: return
            for (id in widgetIds(context)) {
                try {
                    mgr.updateAppWidget(id, buildViews(context, id))
                } catch (_: Throwable) {
                }
            }
        }

        fun updateWidget(context: Context, widgetId: Int) {
            if (widgetId == AppWidgetManager.INVALID_APPWIDGET_ID) return
            try {
                val mgr = AppWidgetManager.getInstance(context) ?: return
                mgr.updateAppWidget(widgetId, buildViews(context, widgetId))
            } catch (_: Throwable) {
            }
        }

        /* ---------- 2회 탭 확인 상태 (첫 탭 시각 · elapsedRealtime) ---------- */
        private fun tapKey(widgetId: Int, contact: Int) = "tap_${widgetId}_${contact}"

        fun firstTapAt(context: Context, widgetId: Int, contact: Int): Long =
            prefs(context).getLong(tapKey(widgetId, contact), 0L)

        fun isConfirming(context: Context, widgetId: Int, contact: Int): Boolean {
            val t = firstTapAt(context, widgetId, contact)
            if (t <= 0L) return false
            return (SystemClock.elapsedRealtime() - t) < CONFIRM_WINDOW_MS
        }

        fun setFirstTap(context: Context, widgetId: Int, contact: Int, at: Long) {
            prefs(context).edit().putLong(tapKey(widgetId, contact), at).apply()
        }

        fun clearFirstTap(context: Context, widgetId: Int, contact: Int) {
            prefs(context).edit().remove(tapKey(widgetId, contact)).apply()
        }

        /* ---------- 위젯 그리기 ---------- */
        fun buildViews(context: Context, widgetId: Int): RemoteViews {
            val views = RemoteViews(context.packageName, R.layout.widget_family_sos)
            val p1 = num1(context)
            val p2 = num2(context)
            val n1 = name1(context)
            val n2 = name2(context)
            val two = confirm2tap(context)
            val c1 = two && p1.isNotEmpty() && isConfirming(context, widgetId, 1)
            val c2 = two && p2.isNotEmpty() && isConfirming(context, widgetId, 2)

            views.setTextViewText(R.id.widget_fs_title, context.getString(R.string.widget_family_sos_title))

            if (p1.isEmpty()) {
                views.setTextViewText(R.id.widget_fs_contact1, context.getString(R.string.widget_family_sos_unset))
                views.setInt(R.id.widget_fs_contact1, "setBackgroundResource", R.drawable.widget_family_sos_btn_unset)
                views.setTextColor(R.id.widget_fs_contact1, 0xFFFFFFFF.toInt())
                views.setOnClickPendingIntent(R.id.widget_fs_contact1, settingsIntent(context))
                views.setTextViewText(R.id.widget_fs_hint, context.getString(R.string.widget_family_sos_unset_hint))
            } else {
                val lab = if (n1.isNotBlank()) "$n1 · ${pretty(p1)}" else pretty(p1)
                views.setTextViewText(R.id.widget_fs_contact1, if (c1) context.getString(R.string.widget_family_sos_confirm_label) else lab)
                views.setInt(R.id.widget_fs_contact1, "setBackgroundResource", if (c1) R.drawable.widget_family_sos_btn_confirm else R.drawable.widget_family_sos_btn)
                views.setTextColor(R.id.widget_fs_contact1, if (c1) 0xFF7F1D1D.toInt() else 0xFFB91C1C.toInt())
                views.setOnClickPendingIntent(R.id.widget_fs_contact1, contactIntent(context, widgetId, 1, p1, two))
                views.setTextViewText(R.id.widget_fs_hint, context.getString(if (c1) R.string.widget_family_sos_confirm_hint else R.string.widget_family_sos_hint))
            }

            if (p2.isEmpty()) {
                views.setViewVisibility(R.id.widget_fs_contact2, View.GONE)
            } else {
                views.setViewVisibility(R.id.widget_fs_contact2, View.VISIBLE)
                val lab2 = if (n2.isNotBlank()) "$n2 · ${pretty(p2)}" else pretty(p2)
                views.setTextViewText(R.id.widget_fs_contact2, if (c2) context.getString(R.string.widget_family_sos_confirm_label) else lab2)
                views.setInt(R.id.widget_fs_contact2, "setBackgroundResource", if (c2) R.drawable.widget_family_sos_btn_confirm else R.drawable.widget_family_sos_btn)
                views.setTextColor(R.id.widget_fs_contact2, if (c2) 0xFF7F1D1D.toInt() else 0xFFB91C1C.toInt())
                views.setOnClickPendingIntent(R.id.widget_fs_contact2, contactIntent(context, widgetId, 2, p2, two))
                if (c2) views.setTextViewText(R.id.widget_fs_hint, context.getString(R.string.widget_family_sos_confirm_hint))
            }
            return views
        }

        /** 번호가 비었을 때 → 앱 설정의 🚨 가족 SOS 위젯 칸 열기 */
        private fun settingsIntent(context: Context): PendingIntent {
            val i = Intent(context, MainActivity::class.java).apply {
                action = QuickTranslateWidget.ACTION_QUICK_MIC
                putExtra(QuickTranslateWidget.EXTRA_WIDGET_ACTION, WIDGET_ACTION_SOS_SETTINGS)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT
            }
            return PendingIntent.getActivity(
                context, REQ_SETTINGS, i, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        /** 가족·지인 버튼 — 기본은 ACTION_DIAL 직행, 2회 탭 모드면 브로드캐스트로 첫 탭을 받는다. */
        private fun contactIntent(context: Context, widgetId: Int, contact: Int, number: String, confirmMode: Boolean): PendingIntent {
            val req = when (contact) {
                1 -> if (confirmMode) REQ_C1_TAP else REQ_C1_DIAL
                else -> if (confirmMode) REQ_C2_TAP else REQ_C2_DIAL
            }
            if (!confirmMode) return dialIntent(context, req, number)
            val i = Intent(context, SosWidgetTapReceiver::class.java).apply {
                action = ACTION_SOS_TAP
                putExtra(EXTRA_WIDGET_ID, widgetId)
                putExtra(EXTRA_CONTACT, contact)
                putExtra(EXTRA_NUMBER, number)
            }
            return PendingIntent.getBroadcast(
                context, req + (widgetId shl 4), i, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        fun dialIntent(context: Context, req: Int, number: String): PendingIntent {
            val uri = Uri.parse("tel:" + sanitize(number))
            val i = Intent(Intent.ACTION_DIAL, uri).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            return PendingIntent.getActivity(
                context, req, i, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        const val EXTRA_NUMBER = "sos_number"

        /** 시스템 '홈 화면에 추가' 콜백에서 위젯을 즉시 그린다 */
        fun pinSuccessPendingIntent(context: Context): PendingIntent? {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return null
            return try {
                val i = Intent(context, SosWidgetProvider::class.java).setAction(ACTION_SOS_TAP + "_PIN")
                PendingIntent.getBroadcast(context, REQ_SETTINGS + 1, i, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
            } catch (_: Throwable) {
                null
            }
        }
    }

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        for (id in appWidgetIds) {
            try {
                appWidgetManager.updateAppWidget(id, buildViews(context, id))
            } catch (_: Throwable) {
            }
        }
    }

    override fun onReceive(context: Context, intent: Intent?) {
        super.onReceive(context, intent)
        try {
            if (intent?.action == ACTION_SOS_TAP + "_PIN") updateAll(context)
        } catch (_: Throwable) {
        }
    }
}
