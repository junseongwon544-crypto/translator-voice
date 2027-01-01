package com.junseongwon.translatorvoice

import android.Manifest
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import com.google.android.gms.location.Geofence
import com.google.android.gms.location.GeofencingClient
import com.google.android.gms.location.GeofencingRequest
import com.google.android.gms.location.LocationServices

/**
 * v435 ✈️ 170번 — 공항 구역 이탈(EXIT) 지오펜스 네이티브 관리
 *
 *  · 배터리 원칙: GPS 를 계속 폴링하지 않는다. 공항 17곳을 GeofencingClient 에 EXIT 전이만 등록해 두고
 *    OS 가 "공항을 빠져나갔다"고 알려 줄 때만 AirportGeofenceReceiver → window.jbAirportTaxi.onAirportExit 로 간다.
 *  · 쿨다운(30분)·ON/OFF 토글·7개 국어 문구·저장 숙소는 웹 모듈(v433-airport-taxi.js)이 맡는다.
 *  · 위치 권한은 앱 시작 시 강제로 묻지 않는다. 사용자가 설정에서 공항 도착 택시 도우미를 켤 때만
 *    MainActivity.enableAirportGeofenceFromWeb() 이 7개 국어 안내 뒤 요청한다.
 */
object AirportGeofenceManager {
    private const val TAG = "TranslatorVoice"

    /** PendingIntent requestCode — 레시버와 같은 값 */
    const val RFU = 17001

    /** 공항 터미널 반경 1.5km — 이 원을 "빠져나가는 순간"(EXIT)만 감지 */
    private const val RADIUS_M = 1500f

    // modules/v433-airport-taxi.js 의 AIRPORTS 와 같은 좌표(WGS84) · 같은 순서
    val AIRPORTS: List<Triple<String, Double, Double>> = listOf(
        Triple("ICN", 37.4602, 126.4407), Triple("GMP", 37.5583, 126.7906),
        Triple("PUS", 35.1796, 128.9382), Triple("CJU", 33.5113, 126.4930),
        Triple("BKK", 13.6900, 100.7501), Triple("DMK", 13.9126, 100.6068),
        Triple("HKT", 8.1132, 98.3169), Triple("CNX", 18.7712, 98.9626),
        Triple("NRT", 35.7720, 140.3929), Triple("HND", 35.5494, 139.7798),
        Triple("KIX", 34.4347, 135.2441), Triple("SGN", 10.8188, 106.6520),
        Triple("HAN", 21.2212, 105.8072), Triple("DAD", 16.0439, 108.1994),
        Triple("PVG", 31.1443, 121.8083), Triple("SZX", 22.6393, 113.8107),
        Triple("HKG", 22.3080, 113.9185)
    )

    /** 앱을 쓰는 동안의 전면 위치 권한(ACCESS_FINE_LOCATION)이 있는가 */
    fun hasForegroundLocation(ctx: Context): Boolean {
        return try {
            ctx.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        } catch (t: Throwable) {
            false
        }
    }

    /** 화면이 꺼져 있어도 감지하는 "항상 허용"(ACCESS_BACKGROUND_LOCATION, Android 10+)이 있는가 */
    fun hasBackgroundLocation(ctx: Context): Boolean {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) return true
        return try {
            ctx.checkSelfPermission(Manifest.permission.ACCESS_BACKGROUND_LOCATION) == PackageManager.PERMISSION_GRANTED
        } catch (t: Throwable) {
            false
        }
    }

    private fun pendingIntent(ctx: Context, create: Boolean): PendingIntent? {
        val i = Intent(ctx, AirportGeofenceReceiver::class.java)
        var flags = if (create) PendingIntent.FLAG_UPDATE_CURRENT else PendingIntent.FLAG_NO_CREATE
        // Android 12+ 부터는 Play Services 가 GeofencingEvent extra 를 채워 넣을 수 있도록 MUTABLE 이어야 한다
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) flags = flags or PendingIntent.FLAG_MUTABLE
        return PendingIntent.getBroadcast(ctx, RFU, i, flags)
    }

    /** 공항 17곳을 EXIT 전이만 등록한다. 위치 권한이 없으면 조용히 false (권한 창을 띄우지 않는다) */
    fun register(ctx: Context): Boolean {
        if (!hasForegroundLocation(ctx)) return false
        return try {
            val client: GeofencingClient = LocationServices.getGeofencingClient(ctx)
            val list = AIRPORTS.map { item ->
                Geofence.Builder()
                    .setRequestId(item.first)
                    .setCircularRegion(item.second, item.third, RADIUS_M)
                    .setTransitionTypes(Geofence.GEOFENCE_TRANSITION_EXIT)   // EXIT 만 — IN/DWELL 은 배터리·소음
                    .setExpirationDuration(Geofence.NEVER_EXPIRE)
                    .build()
            }
            val req = GeofencingRequest.Builder()
                .setInitialTrigger(0)   // 등록 시점에 이미 밖이어도 바로 울리지 않는다
                .addGeofences(list)
                .build()
            val pi = pendingIntent(ctx, true) ?: return false
            client.addGeofences(req, pi)
                .addOnSuccessListener { Log.i(TAG, "v435 공항 지오펜스 등록 완료: " + AIRPORTS.size + "곳") }
                .addOnFailureListener { e -> Log.w(TAG, "v435 공항 지오펜스 등록 실패: " + e.message) }
            true
        } catch (e: SecurityException) {
            Log.w(TAG, "v435 공항 지오펜스 권한 없음: " + e.message)
            false
        } catch (t: Throwable) {
            Log.w(TAG, "v435 공항 지오펜스 등록 예외: " + t.message)
            false
        }
    }

    /** 등록해 둔 공항 지오펜스를 모두 뗀다 (설정 OFF·기능 끔) */
    fun unregister(ctx: Context): Boolean {
        return try {
            val client: GeofencingClient = LocationServices.getGeofencingClient(ctx)
            val pi = pendingIntent(ctx, false)
            if (pi != null) {
                client.removeGeofences(pi)
                    .addOnSuccessListener { Log.i(TAG, "v435 공항 지오펜스 해제 완료(PendingIntent)") }
                    .addOnFailureListener { e -> Log.w(TAG, "v435 공항 지오펜스 해제 실패: " + e.message) }
            }
            client.removeGeofences(AIRPORTS.map { it.first })
                .addOnSuccessListener { Log.i(TAG, "v435 공항 지오펜스 해제 완료(목록)") }
                .addOnFailureListener { e -> Log.w(TAG, "v435 공항 지오펜스 목록 해제 실패: " + e.message) }
            true
        } catch (t: Throwable) {
            Log.w(TAG, "v435 공항 지오펜스 해제 예외: " + t.message)
            false
        }
    }

    /** 웹 토글(localStorage jb433_airport_taxi_on_v1)이 바뀌면 호출 — 켜면 등록, 끄면 해제 */
    fun onEnabledChanged(ctx: Context, enabled: Boolean): Boolean {
        return if (enabled) register(ctx) else unregister(ctx)
    }
}

/**
 * v435 ✈️ 170번 — 위치 권한 안내 문구 7개 국어 (ko · en · ja · zh · th · vi · es)
 *  사용자가 설정에서 공항 도착 택시 도우미를 켤 때만 이 안내 뒤에 권한을 묻는다.
 */
object AirportGeofenceTexts {
    private val T: Map<String, Array<String>> = mapOf(
        "ko" to arrayOf(
            "공항 도착 택시 도우미",
            "공항을 빠져나오면 저장된 숙소까지 부를 현지 택시 앱을 1탭으로 띄워 드려요. 이 기능을 쓰려면 앱을 쓰는 동안의 위치 권한이 필요해요. 허용할까요?",
            "화면이 꺼져 있을 때도 공항 이탈을 감지하려면 위치를 ‘항상 허용’으로 설정해 주세요. 거절해도 앱을 쓰는 동안에는 그대로 동작해요.",
            "허용",
            "취소",
            "위치 권한을 허용해야 공항 도착 택시 도우미를 쓸 수 있어요"
        ),
        "en" to arrayOf(
            "Airport arrival taxi helper",
            "When you leave an airport, it offers the local taxi app to your saved hotel in one tap. This feature needs location permission while you use the app. Allow it?",
            "To detect airport exits while the screen is off, set location to Allow all the time. If you decline, it still works while the app is open.",
            "Allow",
            "Cancel",
            "Location permission is needed for the airport arrival taxi helper"
        ),
        "ja" to arrayOf(
            "空港到着タクシーアシスト",
            "空港を出ると、保存された宿泊先までの現地タクシーアプリをワンタップで表示します。この機能にはアプリ使用中の位置情報許可が必要です。許可しますか？",
            "画面がオフのときも空港の退出を検知するには、位置情報を「常に許可」にしてください。拒否しても、アプリ使用中はそのまま動作します。",
            "許可",
            "キャンセル",
            "空港到着タクシーアシストを使うには位置情報の許可が必要です"
        ),
        "zh" to arrayOf(
            "机场到达打车助手",
            "走出机场后，可一键弹出前往已保存酒店的当地打车应用。此功能需要在使用应用时允许定位权限。是否允许？",
            "要在屏幕关闭时也能检测离开机场，请将定位设为“始终允许”。即使拒绝，应用打开期间仍可正常使用。",
            "允许",
            "取消",
            "需要允许定位权限才能使用机场到达打车助手"
        ),
        "th" to arrayOf(
            "ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน",
            "เมื่อออกจากสนามบิน จะแสดงแอปแท็กซี่ในพื้นที่ไปยังโรงแรมที่บันทึกไว้ในแตะเดียว ฟีเจอร์นี้ต้องใช้สิทธิ์ตำแหน่งขณะใช้งานแอป อนุญาตไหม",
            "หากต้องการตรวจจับการออกจากสนามบินขณะหน้าจอดับ ให้ตั้งค่าตำแหน่งเป็น “อนุญาตตลอดเวลา” หากปฏิเสธ ก็ยังทำงานขณะเปิดแอปได้",
            "อนุญาต",
            "ยกเลิก",
            "ต้องอนุญาตสิทธิ์ตำแหน่งเพื่อใช้ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน"
        ),
        "vi" to arrayOf(
            "Trợ lý taxi khi đến sân bay",
            "Khi rời sân bay, ứng dụng sẽ hiện ứng dụng taxi địa phương tới khách sạn đã lưu chỉ với một lần chạm. Tính năng này cần quyền vị trí khi đang dùng ứng dụng. Cho phép?",
            "Để phát hiện rời sân bay cả khi màn hình tắt, hãy đặt vị trí thành “Cho phép mọi lúc”. Nếu từ chối, tính năng vẫn hoạt động khi ứng dụng đang mở.",
            "Cho phép",
            "Hủy",
            "Cần quyền vị trí để dùng trợ lý taxi khi đến sân bay"
        ),
        "es" to arrayOf(
            "Asistente de taxi al llegar al aeropuerto",
            "Al salir de un aeropuerto, muestra la app de taxi local hasta tu hotel guardado con un toque. Esta función necesita permiso de ubicación mientras usas la app. ¿Permitir?",
            "Para detectar la salida del aeropuerto con la pantalla apagada, configura la ubicación como «Permitir todo el tiempo». Si lo rechazas, seguirá funcionando con la app abierta.",
            "Permitir",
            "Cancelar",
            "Se necesita permiso de ubicación para el asistente de taxi al llegar al aeropuerto"
        )
    )

    private fun row(lang: String): Array<String> = T[lang] ?: T["ko"]!!
    fun title(lang: String): String = row(lang)[0]
    fun foreground(lang: String): String = row(lang)[1]
    fun background(lang: String): String = row(lang)[2]
    fun ok(lang: String): String = row(lang)[3]
    fun cancel(lang: String): String = row(lang)[4]
    fun denied(lang: String): String = row(lang)[5]
}
