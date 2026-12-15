package com.junseongwon.translatorvoice

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.widget.RemoteViews

/**
 * v165 🐝 June bee 빠른 번역 — 홈 화면(바탕화면) 위젯.
 *
 * 준 요청(2026-12-16)
 *   "폰 바탕화면에 위젯 꺼내 두고 버튼 누르면 앱이 열리자마자 해당 언어 수동 모드 마이크가 바로 켜지게."
 *
 *   · 깔끔한 둥근 카드 하나 (🐝 June bee) 안에 큰 버튼 두 개
 *       - 🎤 내 말 (수동)   → MainActivity 를 EXTRA_WIDGET_MIC = "left" 로 연다  → 위쪽(내 언어) 수동 마이크
 *       - 🎤 상대 말 (수동) → MainActivity 를 EXTRA_WIDGET_MIC = "right" 로 연다 → 아래쪽(상대 언어) 수동 마이크
 *   · v166(2026-12-16 준 요청 "그리고 위젯으로도"): 그 아래 작은 줄에 ✈️ 공항 · 비행기
 *       - EXTRA_WIDGET_ACTION = "airport" 로 MainActivity 를 열고 → window.jbWidgetOpenAirport()
 *         → 🛫 공항 혼잡도 · 내 비행기(#airportModal) 창이 바로 열린다 (내 비행기 지연·게이트 확인)
 *       - 두 마이크 버튼은 그대로 (수동 모드 위젯)
 *   · 버튼 글자는 앱에서 고른 지금 언어를 그대로 따라간다 (예: "🇰🇷 한국어 🎤" / "🇹🇭 태국어 🎤").
 *     페이지가 언어를 바꿀 때마다 JsBridge.updateWidgetLangs(left, right) → saveLangs() → 위젯 다시 그리기.
 *   · 앱이 이미 떠 있으면 launchMode=singleTop 이라 onNewIntent 로 들어가 곧바로 마이크가 켜진다.
 *
 * 위젯은 앱이 꺼져 있어도 홈 화면에 남으므로, 마지막으로 고른 언어 이름은 SharedPreferences 에 적어 둔다
 * (jb_widget_prefs — 앱을 지웠다 깔면 기본값 🇰🇷 한국어 / 🇹🇭 태국어).
 */
class QuickTranslateWidget : AppWidgetProvider() {

    override fun onUpdate(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetIds: IntArray
    ) {
        for (id in appWidgetIds) {
            try {
                appWidgetManager.updateAppWidget(id, buildViews(context))
            } catch (e: Exception) {
                // 위젯 하나가 실패해도 나머지는 그대로 그린다
            }
        }
    }

    companion object {
        /** 위젯 버튼을 눌렀을 때 MainActivity 로 가는 액션 */
        const val ACTION_QUICK_MIC = "com.junseongwon.translatorvoice.action.QUICK_MIC"

        /** MainActivity 가 읽는 extra — "left" (내 말) 또는 "right" (상대 말) */
        const val EXTRA_WIDGET_MIC = "widget_mic_side"

        /** v166: 버튼이 시킬 일을 적는 extra — 지금은 "airport" 하나 */
        const val EXTRA_WIDGET_ACTION = "widget_action"

        /** EXTRA_WIDGET_ACTION 값 — 🛫 공항 혼잡도 · 내 비행기 창을 연다 */
        const val WIDGET_ACTION_AIRPORT = "airport"

        /** ✈️ 공항 · 비행기 버튼이 쓰는 액션 */
        const val ACTION_OPEN_AIRPORT = "com.junseongwon.translatorvoice.action.OPEN_AIRPORT"

        const val PREFS = "jb_widget_prefs"
        const val KEY_LEFT = "left_label"
        const val KEY_RIGHT = "right_label"

        /** 앱을 아직 한 번도 안 켰을 때 보이는 기본 이름표 */
        const val DEFAULT_LEFT = "🇰🇷 한국어"
        const val DEFAULT_RIGHT = "🇹🇭 태국어"

        private const val REQ_LEFT = 10
        private const val REQ_RIGHT = 11
        private const val REQ_AIRPORT = 12

        private fun prefs(context: Context) =
            context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

        fun leftLabel(context: Context): String =
            prefs(context).getString(KEY_LEFT, null)?.takeIf { it.isNotBlank() } ?: DEFAULT_LEFT

        fun rightLabel(context: Context): String =
            prefs(context).getString(KEY_RIGHT, null)?.takeIf { it.isNotBlank() } ?: DEFAULT_RIGHT

        /** 버튼 하나의 PendingIntent — 앱을 열면서 어느 쪽 마이크인지 함께 넘긴다 */
        private fun micIntent(context: Context, side: String, reqCode: Int): PendingIntent {
            val intent = Intent(context, MainActivity::class.java).apply {
                action = ACTION_QUICK_MIC
                putExtra(EXTRA_WIDGET_MIC, side)
                // 홈 화면에서 누르면 '새 작업'이 아니라 이미 떠 있는 앱을 그대로 쓴다 (onNewIntent)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP
            }
            return PendingIntent.getActivity(
                context,
                reqCode,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        /** v166 ✈️ 공항 · 비행기 — 앱을 열면서 "airport" 를 넘긴다 (마이크는 켜지 않는다) */
        private fun airportIntent(context: Context): PendingIntent {
            val intent = Intent(context, MainActivity::class.java).apply {
                action = ACTION_OPEN_AIRPORT
                putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_AIRPORT)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP
            }
            return PendingIntent.getActivity(
                context,
                REQ_AIRPORT,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        /** 지금 언어 이름표로 카드 한 장을 그린다 */
        fun buildViews(context: Context): RemoteViews {
            val views = RemoteViews(context.packageName, R.layout.widget_quick_translate)
            // 버튼 글자 = 언어 이름 + 마이크 (예: 🇰🇷 한국어 🎤)
            val left = leftLabel(context) + " 🎤"
            val right = rightLabel(context) + " 🎤"
            views.setTextViewText(R.id.widgetLeftBtn, left)
            views.setTextViewText(R.id.widgetRightBtn, right)
            views.setTextViewText(R.id.widgetTitle, context.getString(R.string.widget_quick_title))
            views.setOnClickPendingIntent(
                R.id.widgetLeftBtn, micIntent(context, "left", REQ_LEFT)
            )
            views.setOnClickPendingIntent(
                R.id.widgetRightBtn, micIntent(context, "right", REQ_RIGHT)
            )
            // v166: ✈️ 공항 · 비행기 — 공항 혼잡도 · 내 비행기 창으로
            views.setTextViewText(
                R.id.widgetAirportBtn, context.getString(R.string.widget_quick_airport)
            )
            views.setOnClickPendingIntent(
                R.id.widgetAirportBtn, airportIntent(context)
            )
            return views
        }

        /** 홈 화면에 놓인 모든 위젯을 다시 그린다 */
        fun refresh(context: Context) {
            try {
                val mgr = AppWidgetManager.getInstance(context) ?: return
                val ids = mgr.getAppWidgetIds(
                    ComponentName(context, QuickTranslateWidget::class.java)
                )
                if (ids == null || ids.isEmpty()) return
                for (id in ids) {
                    try {
                        mgr.updateAppWidget(id, buildViews(context))
                    } catch (e: Exception) {
                        // 무시 — 다음 언어 변경 때 다시 그린다
                    }
                }
            } catch (e: Exception) {
                // 위젯이 없거나 매니저가 없으면 아무 것도 하지 않는다
            }
        }

        /** 앱에서 언어를 바꿨을 때 — 이름표를 저장하고 위젯을 바로 다시 그린다 */
        fun saveLangs(context: Context, left: String?, right: String?) {
            try {
                val ed = prefs(context).edit()
                val l = (left ?: "").trim()
                val r = (right ?: "").trim()
                if (l.isNotEmpty()) ed.putString(KEY_LEFT, l)
                if (r.isNotEmpty()) ed.putString(KEY_RIGHT, r)
                ed.apply()
            } catch (e: Exception) {
                // 저장이 안 돼도 예전 이름표로 계속 동작한다
            }
            refresh(context)
        }
    }
}
