package com.junseongwon.translatorvoice

import android.content.Context
import android.util.Log
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import org.json.JSONArray
import org.json.JSONObject

/**
 * 챕터 3 🐝 BeeChat — FCM 수신 (초안 · v343 적용용)
 *
 *  · 워커(나라)는 data-only 메시지를 보낸다(notification payload 를 쓰면 앱이 채널을 못 고른다).
 *    기대 data 키 (워커 sendFcm 구현 시 합의):
 *      type      : "ch3_msg" | "ch3_call" | "ch3_note"(쪽지 요청) | "ch3_test"
 *      msgId     : 메시지 ID (없으면 callId/시각으로 대체)
 *      callId    : 통화 ID (type=ch3_call)
 *      title     : 알림 제목 (없으면 fromName)
 *      body      : 알림 본문 (미리보기)
 *      fromName  : 보낸 사람 표시 이름
 *      fromAcct  : 보낸 사람 계정 ID (앱에서 화면 이동용)
 *      roomId    : 대화방 ID (있으면)
 *
 *  · 앱이 화면 앞에 있으면(foregroundSink != null) 알림을 띄우지 않고 JS 로 넘긴다:
 *      window.jb342OnPush(json)
 *  · 앱이 뒤에 있으면 BeeChatNotifications 로 알림(사용자 모드 3종 중 선택된 채널).
 *  · 앱이 꺼져 있다가 FCM 으로 깨어난 경우는 앱이 다음에 열렸을 때 JS 가 beechatPushDrain() 으로 가져간다.
 *
 *  ※ google-services.json 이 없으면 FirebaseMessagingService 자체는 등록만 되고 초기화가 안 되어 호출되지 않는다.
 */
object BeeChatPush {
    private const val TAG = "BeeChatPush"
    private const val PREFS = "jb_beechat_push"
    private const val KEY_TOKEN = "fcm_token"
    private const val KEY_QUEUE = "queue"
    private const val MAX_QUEUE = 20

    /** MainActivity 가 화면 앞에 있을 때 등록한다 — (json: String) -> Unit */
    @Volatile var foregroundSink: ((String) -> Unit)? = null

    private fun prefs(ctx: Context) = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun saveToken(ctx: Context, token: String) {
        try {
            if (token.isBlank()) return
            prefs(ctx).edit().putString(KEY_TOKEN, token).apply()
            Log.i(TAG, "FCM 토큰 저장 (${token.length}자)")
        } catch (t: Throwable) { Log.w(TAG, "saveToken 실패: ${t.message}") }
    }

    fun token(ctx: Context): String = try { prefs(ctx).getString(KEY_TOKEN, "") ?: "" } catch (t: Throwable) { "" }

    /** 포그라운드면 바로 JS 로, 아니면 대기열에 쌓는다 */
    fun deliver(ctx: Context, json: String) {
        val sink = foregroundSink
        if (sink != null) {
            try { sink(json); return } catch (t: Throwable) { Log.w(TAG, "foregroundSink 실패: ${t.message}") }
        }
        try {
            val arr = JSONArray(prefs(ctx).getString(KEY_QUEUE, "[]") ?: "[]")
            arr.put(JSONObject(json))
            while (arr.length() > MAX_QUEUE) arr.remove(0)
            prefs(ctx).edit().putString(KEY_QUEUE, arr.toString()).apply()
        } catch (t: Throwable) { Log.w(TAG, "queue 실패: ${t.message}") }
    }

    /** JS AndroidNative.beechatPushDrain() — 쌓인 푸시를 JSON 배열 문자열로 돌려주고 비운다 */
    fun drain(ctx: Context): String {
        return try {
            val raw = prefs(ctx).getString(KEY_QUEUE, "[]") ?: "[]"
            prefs(ctx).edit().putString(KEY_QUEUE, "[]").apply()
            raw
        } catch (t: Throwable) { "[]" }
    }
}

class BeeChatMessagingService : FirebaseMessagingService() {

    override fun onNewToken(token: String) {
        super.onNewToken(token)
        try {
            BeeChatPush.saveToken(applicationContext, token)
            // 앱이 앞에 있으면 JS 에게도 알려준다 → jb342RegisterPush(session) 가 곧바로 /ch3/push/register 호출
            val o = JSONObject().put("type", "token").put("token", token)
            BeeChatPush.deliver(applicationContext, o.toString())
        } catch (t: Throwable) { Log.w("BeeChatFcm", "onNewToken 실패: ${t.message}") }
    }

    override fun onMessageReceived(message: RemoteMessage) {
        super.onMessageReceived(message)
        try {
            val d = message.data
            val type = d["type"] ?: "ch3_msg"
            val o = JSONObject()
            for ((k, v) in d) o.put(k, v)
            o.put("receivedAt", System.currentTimeMillis())
            val json = o.toString()

            // Crashlytics 에 흔적 남기기(초기화 안 됐으면 조용히 무시)
            try {
                if (com.google.firebase.FirebaseApp.getApps(applicationContext).isNotEmpty()) {
                    com.google.firebase.crashlytics.FirebaseCrashlytics.getInstance().log("fcm:$type " + (d["msgId"] ?: d["callId"] ?: ""))
                }
            } catch (t: Throwable) { }

            // 앱이 화면 앞이면 알림 대신 JS 처리 (앱 안에서 말풍선/수신 화면)
            if (BeeChatPush.foregroundSink != null) {
                BeeChatPush.deliver(applicationContext, json)
                return
            }

            when (type) {
                "ch3_call" -> {
                    val callId = d["callId"] ?: return
                    val fromName = d["fromName"] ?: d["from"] ?: ""
                    BeeChatNotifications.showIncomingCall(applicationContext, callId, fromName)
                }
                "ch3_msg", "ch3_note", "ch3_test", "ch3_message", "ch3_friend_request", "ch3_friend_accept", "ch3_request_accepted" -> {
                    val title = d["title"]?.takeIf { it.isNotBlank() }
                        ?: (d["fromName"]?.takeIf { it.isNotBlank() } ?: "🐝 BeeChat")
                    val body = d["body"] ?: d["preview"] ?: "새 메시지가 왔어요"
                    val id = d["msgId"] ?: ("t" + System.currentTimeMillis())
                    BeeChatNotifications.showMessage(applicationContext, title, body, id, d["fromName"] ?: "")
                }
                else -> {
                    val body = d["body"] ?: d["title"] ?: return
                    BeeChatNotifications.showMessage(applicationContext, d["title"] ?: "🐝 BeeChat", body, d["msgId"] ?: "")
                }
            }
        } catch (t: Throwable) {
            Log.w("BeeChatFcm", "onMessageReceived 실패: ${t.message}")
        }
    }
}
