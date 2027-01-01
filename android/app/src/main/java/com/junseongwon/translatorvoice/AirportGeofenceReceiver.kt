package com.junseongwon.translatorvoice

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.util.Log
import com.google.android.gms.location.Geofence
import com.google.android.gms.location.GeofencingEvent

/**
 * v435 ✈️ 170번 — 공항 지오펜스 EXIT 수신기
 *
 *  · AndroidManifest.xml 에 exported=false 로 등록한다 (다른 앱이 호출할 수 없다).
 *  · EXIT 전이만 처리한다. requestId 는 공항 IATA 3자([A-Z]{3})만 받는다.
 *  · ① 앱이 살아 있으면 MainActivity.dispatchAirportExit → window.jbAirportTaxi.onAirportExit(JSON)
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
                Log.w(TAG, "v435 공항 지오펜스 오류 코드: " + ev.errorCode)
                return
            }
            if (ev.geofenceTransition != Geofence.GEOFENCE_TRANSITION_EXIT) return

            val loc = ev.triggeringLocation
            val raw = ev.triggeringGeofences?.firstOrNull()?.requestId ?: ""
            val code = if (CODE_RE.matches(raw)) raw else ""
            val lat = loc?.latitude
            val lng = loc?.longitude

            val handled = MainActivity.instance?.dispatchAirportExit(code, lat, lng) ?: false
            if (!handled) {
                AirportExitNotifier.notify(context.applicationContext, code)
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v435 공항 지오펜스 수신 실패: " + t.message)
        }
    }
}
