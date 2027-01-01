package com.junseongwon.translatorvoice

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.util.Log
import com.google.android.gms.location.Geofence
import com.google.android.gms.location.GeofencingEvent

/**
 * v437 ✈️ 170번 — 공항 여객터미널 지오펜스 ENTER(도착) + EXIT(터미널 나옴) 수신기
 *
 *  · AndroidManifest.xml 에 exported=false 로 등록한다 (다른 앱이 호출할 수 없다).
 *  · requestId 는 공항 IATA 3자("ICN") 또는 추가 터미널("ICN#2") — '#' 앞 3자만 공항 코드로 쓴다.
 *  · 티켓 필터(AirportTriggerJudge.decide)를 통과할 때만 넘긴다:
 *      출발 공항은 절대 차단 · 도착 공항의 도착 -30분~+6시간 창에서만 발동 · 티켓이 없으면 홈 국가 차단·해외 보조 허용
 *  · ① 앱이 살아 있으면 MainActivity.dispatchAirportEnter / dispatchAirportExit → window.jbAirportTaxi.onAirportExit(JSON)
 *    ② 앱이 없으면 AirportExitNotifier 로 알림을 띄우고, 누르면 MainActivity 가 같은 코드로 열린다.
 */
class AirportGeofenceReceiver : BroadcastReceiver() {

    companion object {
        private const val TAG = "TranslatorVoice"
        private val CODE_RE = Regex("^[A-Z]{3}$")
    }

    @Suppress("DEPRECATION")
    override fun onReceive(context: Context?, intent: Intent?) {
        if (context == null || intent == null) return
        try {
            val ev = GeofencingEvent.fromIntent(intent) ?: return
            if (ev.hasError()) {
                Log.w(TAG, "v437 공항 지오펜스 오류 코드: " + ev.errorCode)
                return
            }
            val tr = ev.geofenceTransition
            if (tr != Geofence.GEOFENCE_TRANSITION_ENTER && tr != Geofence.GEOFENCE_TRANSITION_EXIT) return
            val transition = if (tr == Geofence.GEOFENCE_TRANSITION_ENTER) "ENTER" else "EXIT"

            val loc = ev.triggeringLocation
            val raw = ev.triggeringGeofences?.firstOrNull()?.requestId ?: ""
            val base = raw.substringBefore('#')                 // v437: "ICN#2" → "ICN"
            val code = if (CODE_RE.matches(base)) base else ""
            if (code.isEmpty()) return

            /* v437 — 티켓 기준 도착 공항 필터 (출발 공항 절대 차단 · 도착 창 · 홈 국가 폴백) */
            val appCtx = context.applicationContext
            val now = System.currentTimeMillis()
            val tickets = AirportGeofenceManager.loadTickets(appCtx)
            val home = AirportGeofenceManager.loadHomeCountry(appCtx)
            val dec = AirportTriggerJudge.decide(code, now, tickets, home, AirportGeofenceManager.countryOf(code))
            Log.i(TAG, "v437 공항 지오펜스 수신: code=$code transition=$transition trigger=${dec.trigger} reason=${dec.reason}")
            if (!dec.trigger) return

            val lat = loc?.latitude
            val lng = loc?.longitude

            val handled = if (transition == "ENTER")
                (MainActivity.instance?.dispatchAirportEnter(code, lat, lng) ?: false)
            else
                (MainActivity.instance?.dispatchAirportExit(code, lat, lng) ?: false)
            if (!handled) {
                AirportExitNotifier.notify(context.applicationContext, code, transition)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v437 공항 지오펜스 수신 실패: " + t.message)
        }
    }
}
