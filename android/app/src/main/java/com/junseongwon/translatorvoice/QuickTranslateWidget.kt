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
 *   · v181(2026-12-17): 한 카드 안에 최근 번역 원문(예: 한국어) / 번역문(예: 영어)을 위아래로 같이 보여 주고,
 *     그 아래 🎤 언어 버튼 두 개를 둔다. 버튼을 누르면 메인 앱을 통째로 열지 않고 바탕화면 위에
 *     WidgetMiniTranslateActivity 미니 번역 팝업 카드가 바로 떠서 듣기 → 번역 → 읽기까지 끝낸다.
 *     번역이 끝나면 saveRecent() 로 최근 원문·번역문을 저장해 위젯 카드에 바로 함께 표시한다.
 *   · 버튼 글자는 앱에서 고른 지금 언어를 그대로 따라간다 (예: "🇰🇷 한국어" / "🇺🇸 영어").
 *     페이지가 언어를 바꿀 때마다 JsBridge.updateWidgetLangs(left, right) → saveLangs() → 위젯 다시 그리기.
 *   · 앱이 이미 떠 있으면 launchMode=singleTop 이라 onNewIntent 로 들어가 곧바로 마이크가 켜진다.
 *
 *   · v202(2026-12-18): 아래 한 줄을 반반으로 — 📸 카메라 번역 | ✈️ 공항 · 비행기
 *       - 📸 카메라 번역 → EXTRA_WIDGET_ACTION = "camera" 로 MainActivity 를 열고 → window.jbWidgetAction('camera')
 *         → 앱이 바로 카메라 번역으로 뜼다 (미니 팝업의 카메라 번역과 같은 길)
 *       - ✈️ 공항 · 비행기 버튼은 그대로 (바로 옆 반반)
 *   · v205(2026-12-18 최종): 위젯 하단 줄을 3버튼으로 확정 — 이전 📸 카메라 · ✈️ 공항은 뺀다
 *       - 🍽️ 메뉴주문 → EXTRA_WIDGET_ACTION = "menu" → window.jbWidgetAction('menu') → 책자형 메뉴주문 창
 *       - 🚕 택시 → "taxi" → window.jbWidgetAction('taxi') → 택시 부르기 창
 *       - 🪪 출국심사 → "exam" → window.jbWidgetAction('exam') → 기존 지문/비밀번호 잠금 먼저 → 출국심사 한꺼번에 보기
 *   · 위젯은 앱이 꺼져 있어도 홈 화면에 남으므로 마지막 언어는 SharedPreferences 에 적어 둔다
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

        /** v185: 미니 팝업의 📸 카메라 번역 버튼이 넘기는 값 — MainActivity 가 카메라 번역을 바로 연다 */
        const val WIDGET_ACTION_CAMERA = "camera"

        /** v205 하단 3버튼 — 🍽️ 메뉴주문 = "menu" · 🪪 출국심사 = "exam"
         *  v215: 🚕 택시 버튼을 🆘 SOS 로 교체 — "sos" → window.jbWidgetAction('sos') → 여권 정보의 비상 연락처·위치·문구로 긴급 문자(sms:) */
        const val WIDGET_ACTION_MENU = "menu"
        const val WIDGET_ACTION_SOS = "sos"
        const val WIDGET_ACTION_EXAM = "exam"
        /** v215 이전 이름 (호환용 — 이제 쓰지 않는다) */
        @Deprecated("v215: replaced by WIDGET_ACTION_SOS")
        const val WIDGET_ACTION_TAXI = "taxi"
        /** v181: 미니 번역 팝업 카드(WidgetMiniTranslateActivity)가 읽는 extra — "left" / "right" */
        const val EXTRA_MINI_SIDE = "widget_mic_side"

        const val PREFS = "jb_widget_prefs"
        const val KEY_LEFT = "left_label"
        const val KEY_RIGHT = "right_label"
        /** v181: 버튼 이름표와 함께 저장하는 언어 코드 (ko / en / th …) */
        const val KEY_LEFT_CODE = "left_code"
        const val KEY_RIGHT_CODE = "right_code"
        /** v185: 미니 팝업에서 언어를 바꾼 시각 — 앱이 켜질 때 이 값이 더 새로우면 위젯 언어를 따라간다 */
        const val KEY_LANG_STAMP = "lang_stamp"

        /** v181: 위젯 카드에 위아래로 같이 보여 줄 최근 번역 (원문 · 번역문 · 각 언어 이름표) */
        const val KEY_RECENT_SRC = "recent_src"
        const val KEY_RECENT_TGT = "recent_tgt"
        const val KEY_RECENT_SRC_LABEL = "recent_src_label"
        const val KEY_RECENT_TGT_LABEL = "recent_tgt_label"

        /** 앱을 아직 한 번도 안 켰을 때 보이는 기본 이름표 — v181: 한국어 / 영어 */
        const val DEFAULT_LEFT = "🇰🇷 한국어"
        const val DEFAULT_RIGHT = "🇺🇸 영어"
        const val DEFAULT_LEFT_CODE = "ko"
        const val DEFAULT_RIGHT_CODE = "en"

        private const val REQ_LEFT = 10
        private const val REQ_RIGHT = 11
        private const val REQ_AIRPORT = 12
        /** v202: 위젯 아래 📸 카메라 번역 버튼 */
        private const val REQ_CAMERA = 13
        /** v205: 위젯 하단 3버튼 — 🍽️ 메뉴주문 · 🚕 택시 · 🪪 출국심사
         *  v215: 🚕 택시 → 🆘 SOS */
        private const val REQ_MENU = 14
        private const val REQ_SOS = 15
        private const val REQ_EXAM = 16

        private fun prefs(context: Context) =
            context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

        fun leftLabel(context: Context): String =
            prefs(context).getString(KEY_LEFT, null)?.takeIf { it.isNotBlank() } ?: DEFAULT_LEFT

        fun rightLabel(context: Context): String =
            prefs(context).getString(KEY_RIGHT, null)?.takeIf { it.isNotBlank() } ?: DEFAULT_RIGHT

        fun leftCode(context: Context): String =
            prefs(context).getString(KEY_LEFT_CODE, null)?.takeIf { it.isNotBlank() } ?: DEFAULT_LEFT_CODE

        fun rightCode(context: Context): String =
            prefs(context).getString(KEY_RIGHT_CODE, null)?.takeIf { it.isNotBlank() } ?: DEFAULT_RIGHT_CODE

        /**
         * v181: 버튼 하나의 PendingIntent — 메인 앱(MainActivity)을 통째로 열지 않고
         * 바탕화면 위에 작은 미니 번역 팝업 카드(WidgetMiniTranslateActivity)만 바로 띄운다.
         * 어느 쪽 언어로 들을지("left"|"right")를 함께 넘긴다.
         */
        private fun micIntent(context: Context, side: String, reqCode: Int): PendingIntent {
            val intent = Intent(context, WidgetMiniTranslateActivity::class.java).apply {
                action = ACTION_QUICK_MIC
                putExtra(EXTRA_WIDGET_MIC, side)
                putExtra(EXTRA_MINI_SIDE, side)
                // 홈 화면 위에 새 작업으로 띄우고, 최근 앱 목록에는 남기지 않는다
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

        /**
         * v202 📸 카메라 번역 — 앱을 열면서 "camera" 를 넘긴다 (MainActivity → window.jbWidgetAction('camera'))
         * 안드로이드 12+ 에서는 앱을 이미 열어 둔 채로 눌러도 새 창이 쌓이지 않게 REORDER_TO_FRONT 를 붙인다.
         */
        private fun cameraIntent(context: Context): PendingIntent {
            val intent = Intent(context, MainActivity::class.java).apply {
                action = ACTION_QUICK_MIC
                putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_CAMERA)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or
                    Intent.FLAG_ACTIVITY_REORDER_TO_FRONT
            }
            return PendingIntent.getActivity(
                context,
                REQ_CAMERA,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        /** v205 🍽️ 메뉴주문 — 앱을 열면서 "menu" 를 넘긴다 → window.jbWidgetAction('menu') → 책자형 메뉴주문 창 */
        private fun menuIntent(context: Context): PendingIntent {
            val intent = Intent(context, MainActivity::class.java).apply {
                action = ACTION_QUICK_MIC
                putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_MENU)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or
                    Intent.FLAG_ACTIVITY_REORDER_TO_FRONT
            }
            return PendingIntent.getActivity(
                context,
                REQ_MENU,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        /** v215 🆘 SOS — 앱을 열면서 "sos" 를 넘긴다 → window.jbWidgetAction('sos')
         *  → 여권 정보에 저장된 비상 연락처 + 현재 GPS 위치/구글 지도 링크 + 사용자 문구가 채워진 긴급 문자(sms:) 발송을 바로 실행.
         *  비상 연락처가 아직 없으면 앱의 여권 정보 비상연락처 입력으로 안내한다. */
        private fun sosIntent(context: Context): PendingIntent {
            val intent = Intent(context, MainActivity::class.java).apply {
                action = ACTION_QUICK_MIC
                putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_SOS)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or
                    Intent.FLAG_ACTIVITY_REORDER_TO_FRONT
            }
            return PendingIntent.getActivity(
                context,
                REQ_SOS,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        /** v205 🪪 출국심사 — 앱을 열면서 "exam" 을 넘긴다 → window.jbWidgetAction('exam')
         *  → 지문/비밀번호 잠금을 먼저 통과한 뒤 출국심사 한꺼번에 보기 창을 연다 */
        private fun examIntent(context: Context): PendingIntent {
            val intent = Intent(context, MainActivity::class.java).apply {
                action = ACTION_QUICK_MIC
                putExtra(EXTRA_WIDGET_ACTION, WIDGET_ACTION_EXAM)
                flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP or
                    Intent.FLAG_ACTIVITY_REORDER_TO_FRONT
            }
            return PendingIntent.getActivity(
                context,
                REQ_EXAM,
                intent,
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
        }

        /** 지금 언어 이름표로 카드 한 장을 그린다 */
        fun buildViews(context: Context): RemoteViews {
            val views = RemoteViews(context.packageName, R.layout.widget_quick_translate)
            // 버튼 글자 = 마이크 + 언어 이름 (v181: 🎤 🇰🇷 한국어 / 🎤 🇺🇸 영어)
            val left = "🎤 " + leftLabel(context)
            val right = "🎤 " + rightLabel(context)
            views.setTextViewText(R.id.widgetLeftBtn, left)
            views.setTextViewText(R.id.widgetRightBtn, right)
            views.setTextViewText(R.id.widgetTitle, context.getString(R.string.widget_quick_title))
            // v181: 한 카드 안에 최근 번역 원문(위) / 번역문(아래)을 함께 보여 준다
            val p = prefs(context)
            val src = p.getString(KEY_RECENT_SRC, null)?.takeIf { it.isNotBlank() }
            val tgt = p.getString(KEY_RECENT_TGT, null)?.takeIf { it.isNotBlank() }
            val srcLabel = p.getString(KEY_RECENT_SRC_LABEL, null)?.takeIf { it.isNotBlank() } ?: leftLabel(context)
            val tgtLabel = p.getString(KEY_RECENT_TGT_LABEL, null)?.takeIf { it.isNotBlank() } ?: rightLabel(context)
            views.setTextViewText(R.id.widgetSrcLang, srcLabel)
            views.setTextViewText(R.id.widgetTgtLang, tgtLabel)
            views.setTextViewText(
                R.id.widgetSrcText,
                src ?: context.getString(R.string.widget_quick_empty_src)
            )
            views.setTextViewText(
                R.id.widgetTgtText,
                tgt ?: context.getString(R.string.widget_quick_empty_tgt)
            )
            views.setOnClickPendingIntent(
                R.id.widgetLeftBtn, micIntent(context, "left", REQ_LEFT)
            )
            views.setOnClickPendingIntent(
                R.id.widgetRightBtn, micIntent(context, "right", REQ_RIGHT)
            )
            // v205(최종): 하단 3버튼 — 🍽️ 메뉴주문 | 🚕 택시 | 🪪 출국심사(잠금 먼저)
            //   (이전 v202 📸 카메라 번역 · v166 ✈️ 공항 버튼은 위젯에서 뺐다)
            views.setTextViewText(
                R.id.widgetMenuBtn, context.getString(R.string.widget_quick_menu)
            )
            views.setOnClickPendingIntent(
                R.id.widgetMenuBtn, menuIntent(context)
            )
            views.setTextViewText(
                R.id.widgetSosBtn, context.getString(R.string.widget_quick_sos)
            )
            views.setOnClickPendingIntent(
                R.id.widgetSosBtn, sosIntent(context)
            )
            views.setTextViewText(
                R.id.widgetExamBtn, context.getString(R.string.widget_quick_exam)
            )
            views.setOnClickPendingIntent(
                R.id.widgetExamBtn, examIntent(context)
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

        /** v181: 앱에서 고른 언어 코드(ko/en/th …)를 저장한다 — 미니 팝업의 듣기·번역·읽기에 쓴다 */
        fun saveCodes(context: Context, left: String?, right: String?) {
            try {
                val ed = prefs(context).edit()
                val l = (left ?: "").trim()
                val r = (right ?: "").trim()
                if (l.isNotEmpty()) ed.putString(KEY_LEFT_CODE, l)
                if (r.isNotEmpty()) ed.putString(KEY_RIGHT_CODE, r)
                ed.apply()
            } catch (e: Exception) {
                // 저장이 안 돼도 기본 언어 코드로 계속 동작한다
            }
            refresh(context)
        }

        /**
         * v185: 미니 번역 팝업(WidgetMiniTranslateActivity)에서 언어를 바꿨을 때 —
         * 버튼 이름표와 언어 코드를 앱과 같은 칸(KEY_LEFT/KEY_RIGHT/KEY_*_CODE)에 그대로 적고
         * 바뀐 시각(KEY_LANG_STAMP)을 남긴다. 메인 앱은 이 시각을 보고 위젯 언어를 따라간다.
         */
        fun saveMiniLangs(context: Context, leftLabel: String?, rightLabel: String?, leftCode: String?, rightCode: String?) {
            try {
                val ed = prefs(context).edit()
                val l = (leftLabel ?: "").trim()
                val r = (rightLabel ?: "").trim()
                val lc = (leftCode ?: "").trim()
                val rc = (rightCode ?: "").trim()
                if (l.isNotEmpty()) ed.putString(KEY_LEFT, l)
                if (r.isNotEmpty()) ed.putString(KEY_RIGHT, r)
                if (lc.isNotEmpty()) ed.putString(KEY_LEFT_CODE, lc)
                if (rc.isNotEmpty()) ed.putString(KEY_RIGHT_CODE, rc)
                ed.putLong(KEY_LANG_STAMP, System.currentTimeMillis())
                ed.apply()
            } catch (e: Exception) {
                // 저장이 안 돼도 팝업은 그대로 동작한다
            }
            refresh(context)
        }

        /** v185: 지금 위젯이 쓰는 언어 네 가지를 JSON 으로 — 앱(JsBridge.getWidgetLangs)이 읽어 간다 */
        fun widgetLangsJson(context: Context): String {
            return try {
                val o = org.json.JSONObject()
                o.put("leftLabel", leftLabel(context))
                o.put("rightLabel", rightLabel(context))
                o.put("leftCode", leftCode(context))
                o.put("rightCode", rightCode(context))
                o.put("stamp", prefs(context).getLong(KEY_LANG_STAMP, 0L))
                o.toString()
            } catch (e: Exception) {
                "{}"
            }
        }

        /** v181: 미니 팝업에서 번역이 끝나면 최근 원문·번역문을 저장해 위젯 카드에 함께 보여 준다 */
        fun saveRecent(context: Context, src: String?, tgt: String?, srcLabel: String?, tgtLabel: String?) {
            try {
                val ed = prefs(context).edit()
                val s = (src ?: "").trim()
                val t = (tgt ?: "").trim()
                if (s.isNotEmpty()) ed.putString(KEY_RECENT_SRC, s)
                if (t.isNotEmpty()) ed.putString(KEY_RECENT_TGT, t)
                val sl = (srcLabel ?: "").trim()
                val tl = (tgtLabel ?: "").trim()
                if (sl.isNotEmpty()) ed.putString(KEY_RECENT_SRC_LABEL, sl)
                if (tl.isNotEmpty()) ed.putString(KEY_RECENT_TGT_LABEL, tl)
                ed.apply()
            } catch (e: Exception) {
                // 저장이 안 돼도 팝업 자체는 그대로 동작한다
            }
            refresh(context)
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
