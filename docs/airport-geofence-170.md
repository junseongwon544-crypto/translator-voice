# 170번 — 공항 구역 이탈 감지 → 여행자 AI 비서 자동 실행 ("택시 호출할까요?")

Android 네이티브(`GeofencingClient` EXIT)가 공항을 빠져나오는 순간을 **한 번만** 감지해
WebView 안 `modules/v433-airport-taxi.js` 의 `window.jbAirportTaxi.onAirportExit(info)` 를
호출하면, 앱이 저장된 숙소와 현지 택시 앱을 1탭 시트로 띄운다.

> 배터리 원칙: **계속 GPS 를 폴링하지 않는다.** Geofence 17곳을 등록해 두고 OS 가 EXIT
> 전이를 올려 줄 때만 깨어난다. 쿨다운(30분)·ON/OFF 토글·7개 국어 문구는 전부 웹 모듈이 처리한다.

## 1. 웹 브리지 계약 (이미 이 브랜치에 구현됨)

`window.jbAirportTaxi`:

| 메서드 | 용도 |
|---|---|
| `onAirportExit({ airportCode, airportName, country, lat, lng })` | 네이티브가 호출하는 진입점. `airportCode`(IATA 3자) 또는 `lat/lng`(20km 내 최근접 공항) 중 하나면 된다. 반환값 `{ shown, reason: 'off' \| 'cooldown' \| 'unknown_airport', cc, apps }` |
| `simulateExit('BKK')` | 테스트·QA 용. 같은 규칙(토글·쿨다운) 적용 |
| `isEnabled()` / `setEnabled(bool)` | `localStorage['jb433_airport_taxi_on_v1']` (`'0'` 이면 OFF, 기본 ON) |
| `getAirports()` | 내장 공항 17곳 `{ code, country, lat, lng, name }` |
| `getCountryApps(cc)` | 나라별 택시 앱 `{ name, pkg, web, top }` |
| `resetCooldown()` | 쿨다운 기록(`jb433_airport_taxi_last_v1`) 삭제 |
| `close()` / `isOpen()` | 시트 닫기·열림 확인 |
| `speak()` | 탭했을 때만 TTS(`jb318.speakText`) 로 읽어 주기 |

내장 공항: `ICN GMP PUS CJU`(KR) · `BKK DMK HKT CNX`(TH) · `NRT HND KIX`(JP) ·
`SGN HAN DAD`(VN) · `PVG SZX`(CN) · `HKG`(HK). 나라별 앱: KR 카카오 T·Uber,
TH Grab·Bolt, VN Grab·Xanh SM(`com.gsm.customer`), JP GO·Uber, CN 고덕지도(Amap)·DiDi,
HK·그 밖 Uber. 저장 숙소는 기존 `v291HotelBase()` → `v169TodayHotel()` →
`jb169_vault_meta_v1` 순서로 읽는다(새 저장소 없음).

## 2. Android 매니페스트·권한

```xml
<!-- AndroidManifest.xml -->
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
<!-- 배경에서도 감지하려면(Android 10+, 사용자에게 "항상 허용" 동의를 받은 경우에만 동작) -->
<uses-permission android:name="android.permission.ACCESS_BACKGROUND_LOCATION" />

<receiver
    android:name=".AirportGeofenceReceiver"
    android:exported="false" />
```

- `ACCESS_FINE_LOCATION` 은 이미 위치 기능(주변 명소·환율·날씨)에서 쓰는 런타임 권한과 같다.
- **전면 위치만으로 충분하다**: 앱을 쓰다가 공항을 빠져나오는 순간(도착 유도·지도·택시 앱 다녀오기 등)에
  감지된다. 화면이 꺼져 있을 때도 알림을 받고 싶으면 `ACCESS_BACKGROUND_LOCATION`("항상 허용")을
  별도로 안내·요청하고, 거절되면 전면 권한만으로 등록한다. `SCHEDULE_EXACT_ALARM` 은 필요 없다.
- 가입 유도(동의) 문구는 기존 권한 안내 화면(`필수 권한 한눈에 보기`)에 한 줄로 추가한다.

## 3. Geofence 등록 (예: `AirportGeofenceManager.kt`)

```kotlin
package com.junseongwon.translatorvoice

import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.location.Location
import android.os.Build
import com.google.android.gms.location.Geofence
import com.google.android.gms.location.GeofenceStatusCodes
import com.google.android.gms.location.GeofencingClient
import com.google.android.gms.location.GeofencingRequest
import com.google.android.gms.location.LocationServices

object AirportGeofenceManager {
    private const val RFU = 17001

    // modules/v433-airport-taxi.js 의 AIRPORTS 와 같은 좌표(WGS84).
    // 웹이 단일 원본이므로 빌드 시 window.jbAirportTaxi.getAirports() 를 그대로 받아 써도 된다.
    private val AIRPORTS = listOf(
        Triple("ICN", 37.4602, 126.4407), Triple("GMP", 37.5583, 126.7906),
        Triple("PUS", 35.1796, 128.9382), Triple("CJU", 33.5113, 126.4930),
        Triple("BKK", 13.6900, 100.7501), Triple("DMK", 13.9126, 100.6068),
        Triple("HKT", 8.1132, 98.3169),  Triple("CNX", 18.7712, 98.9626),
        Triple("NRT", 35.7720, 140.3929), Triple("HND", 35.5494, 139.7798),
        Triple("KIX", 34.4347, 135.2441), Triple("SGN", 10.8188, 106.6520),
        Triple("HAN", 21.2212, 105.8072), Triple("DAD", 16.0439, 108.1994),
        Triple("PVG", 31.1443, 121.8083), Triple("SZX", 22.6393, 113.8107),
        Triple("HKG", 22.3080, 113.9185)
    )

    fun register(ctx: Context) {
        val client: GeofencingClient = LocationServices.getGeofencingClient(ctx)
        val list = AIRPORTS.map { (code, lat, lng) ->
            Geofence.Builder()
                .setRequestId(code)
                .setCircularRegion(lat, lng, 1500f)          // 공항 터미널 반경 1.5km
                .setTransitionTypes(Geofence.GEOFENCE_TRANSITION_EXIT) // EXIT 만! (진입은 배터리·소음)
                .setExpirationDuration(Geofence.NEVER_EXPIRE)
                .build()
        }
        val req = GeofencingRequest.Builder()
            .setInitialTrigger(0)                              // 등록 시점에 이미 밖이어도 바로 안 울림
            .addGeofences(list)
            .build()
        val pi = PendingIntent.getBroadcast(
            ctx, RFU, Intent(ctx, AirportGeofenceReceiver::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_MUTABLE
        )
        try {
            client.addGeofences(req, pi)
        } catch (e: SecurityException) {
            // 위치 권한 없음 → 조용히 넘어간다 (권한 허용 뒤 다시 호출)
        }
    }

    fun unregister(ctx: Context) {
        val pi = PendingIntent.getBroadcast(
            ctx, RFU, Intent(ctx, AirportGeofenceReceiver::class.java),
            PendingIntent.FLAG_NO_CREATE or PendingIntent.FLAG_MUTABLE
        ) ?: return
        LocationServices.getGeofencingClient(ctx).removeGeofences(pi)
    }

    fun onEnabledChanged(ctx: Context, enabled: Boolean) {
        // 웹 토글(localStorage jb433_airport_taxi_on_v1)이 바뀌면 호출해 주면 배터리를 더 아낀다.
        if (enabled) register(ctx) else unregister(ctx)
    }
}
```

호출 지점(제안):
- `MainActivity.onCreate` 에서 권한이 이미 있으면 `AirportGeofenceManager.register(this)` (위치 권한 허용
  콜백에서도 호출). 앱을 다시 열 때마다 `addGeofences` 를 같은 `PendingIntent` 로 다시 불러도 안전하다.
- 앱 시작 시 `jsBridge` 가 `localStorage['jb433_airport_taxi_on_v1'] !== '0'` 여부를 확인해
  `onEnabledChanged(ctx, enabled)` 로 반영.
- 위치 권한이 회수되면 `unregister` 는 OS 가 자동 정리한다.

## 4. BroadcastReceiver — EXIT 를 JsBridge 로 넘기기

```kotlin
package com.junseongwon.translatorvoice

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import com.google.android.gms.location.Geofence
import com.google.android.gms.location.GeofencingEvent

class AirportGeofenceReceiver : BroadcastReceiver() {
    override fun onReceive(ctx: Context, intent: Intent) {
        val ev = GeofencingEvent.fromIntent(intent) ?: return
        if (ev.hasError()) return
        if (ev.geofenceTransition != Geofence.GEOFENCE_TRANSITION_EXIT) return

        val loc = ev.triggeringLocation
        val ids = ev.triggeringGeofences?.map { it.requestId } ?: emptyList()
        val code = ids.firstOrNull().orEmpty()

        // ① 앱이 살아 있으면 WebView 브리지로 바로 전달 (앱이 스스로 시트를 띄운다)
        val ok = MainActivity.instance?.dispatchAirportExit(
            code, loc?.latitude, loc?.longitude
        ) ?: false

        // ② 앱이 없을 때만 알림으로 대신 깨운다 → 누르면 MainActivity 열면서 같은 코드 전달
        if (!ok) AirportExitNotifier.notify(ctx, code)
    }
}
```

`MainActivity` (기존 `JsBridge` 옆에 최소 추가):

```kotlin
class MainActivity : AppCompatActivity() {
    companion object { @JvmStatic var instance: MainActivity? = null }

    override fun onDestroy() { if (instance === this) instance = null; super.onDestroy() }

    /** Geofence EXIT → WebView 의 window.jbAirportTaxi.onAirportExit(...) 호출 */
    fun dispatchAirportExit(code: String, lat: Double?, lng: Double?): Boolean {
        val wv = webView ?: return false
        wv.post {
            val info = buildString {
                append("{"); append("\"airportCode\":\"").append(code.replace("\"", "")).append("\"")
                if (lat != null) append(",\"lat\":").append(lat)
                if (lng != null) append(",\"lng\":").append(lng)
                append("}")
            }
            wv.evaluateJavascript(
                "try{window.jbAirportTaxi&&window.jbAirportTaxi.onAirportExit($info)}catch(e){}",
                null
            )
        }
        return true
    }

    // 알림을 눌러 들어온 경우: onPageFinished 뒤 같은 브리지 호출
    private var pendingAirportExit: String? = null
    private fun deliverPendingAirportExit() {
        val code = pendingAirportExit ?: return
        pendingAirportExit = null
        dispatchAirportExit(code, null, null)
    }
}
```

기존 `JsBridge` 에 JS 가 부를 수 있는 선택 메서드(있으면 좋음):

```kotlin
@JavascriptInterface
fun setAirportGeofenceEnabled(on: Boolean) {
    AirportGeofenceManager.onEnabledChanged(this@MainActivity, on)
}
```

그리고 웹 `v433-airport-taxi.js` 는 `setEnabled()` 때 `AndroidBridge` 에 이 메서드가 있으면
알아서 호출하도록 추후 한 줄 붙이면 된다(현재 브랜치에서는 Kotlin 미수정).

- `AirportExitNotifier` 는 기존 알림 채널(없으면 `"airport_taxi"` 채널 하나 생성)로 "공항에 도착했어요 —
  누르면 택시 앱을 열어 드려요" 알림을 띄우고 `PendingIntent` 의 extra `code` 로 MainActivity 를 연다.
- `PendingIntent.FLAG_MUTABLE` 대신 `FLAG_IMMUTABLE` 도 가능(extra 를 안 불러도 됨: requestId 가 곧 code).

## 5. 네이티브에서 조심할 점

1. **EXIT 만 등록**하고 `setInitialTrigger(0)` 을 준다. 등록 직후 이미 공항 밖이라는 이유로 바로 울리면
   안 된다. IN/DWELL 은 배터리·체감 소음 때문에 쓰지 않는다(`GeofencingClient` 최대 100개 — 17곳은 여유).
2. 문구·쿨다운(30분)·ON/OFF 는 웹이 한다. 네이티브는 `onAirportExit` 만 부르고 끝낸다.
3. `ACCESS_BACKGROUND_LOCATION` 은 거절돼도 앱이 죽지 않게 `try/catch(SecurityException)`.
4. 웹이 아직 로드되지 않았으면 `onPageFinished` 뒤로 `pendingAirportExit` 를 미뤄 둔다.
5. `evaluateJavascript` 문자열에 code 는 `[A-Z]{3}` 만, lat/lng 는 `Double` 로만 넣어 주입을 막는다.
6. 기존 `MainActivity` 의 169(상태바·내비바 숨김) · 16KB 페이지 정렬 · 기존 JsBridge 메서드 이름은 건드리지 않는다.

## 6. QA

- 웹: `tests/v433_airport_taxi_qa.py` — `simulateExit('BKK')` 7개 국어, 저장 숙소 표시·복사/지도,
  토글 OFF 억제, 쿨다운 중복 차단, 나라별 앱, 콘솔 오류 0, `index.html` < 4,290,000 B.
- 기기: 공항에서 나오는 길에 EXIT 가 한 번 울리고 시트가 뜨는지, 30분 안에 다시 들어갔다 나와도
  두 번 뜨지 않는지, 설정 토글을 끄면 멈추는지, 배터리 소모 통계에 위치 폴링이 없는지 확인한다.
