package com.junseongwon.translatorvoice

import android.Manifest
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.content.pm.PackageManager
import android.os.Build
import android.util.Log
import com.google.android.gms.location.Geofence
import com.google.android.gms.location.GeofencingClient
import com.google.android.gms.location.GeofencingRequest
import com.google.android.gms.location.LocationServices
import org.json.JSONArray
import org.json.JSONObject
import java.util.Locale

/** v437 ✈️ 170번 — 등록 항공권 필터용 티켓 (PII 없음 · 공항 코드와 도착 시각만) */
data class FlightTicket(val dep: String, val arr: String, val arrTime: Long)

/** v437 ✈️ 170번 — 공항 트리거 판단 결과 (trigger · reason · arrTime) */
data class TriggerDecision(val trigger: Boolean, val reason: String, val arrTime: Long = 0L)

/**
 * v437 ✈️ 170번 — 티켓 기준 도착 공항 필터 (Kotlin · modules/v433-airport-taxi.js 의 explainAirportTrigger 와 같은 로직)
 *
 *  · 등록 항공권이 있으면(도착 +24시간 뒤 만료):
 *      ① 출발 공항(도착 24시간 전 ~ 도착 +6시간) → 절대 차단 (reason "departure_block")
 *      ② 도착 공항이고 도착 시각 -30분 ~ +6시간 창 안 → 발동 (reason "arrival_window")
 *      ③ 그 밖(창 밖 · 다른 공항) → 미발동
 *  · 등록 항공권이 없으면(폴백): 홈 국가(기본 KR) 공항은 차단, 해외 공항만 보조 허용
 */
object AirportTriggerJudge {
    const val ARRIVE_BEFORE_MS = 30L * 60L * 1000L             // 도착 30분 전부터 발동
    const val ARRIVE_AFTER_MS = 6L * 60L * 60L * 1000L          // 도착 6시간 후까지
    const val DEPART_BEFORE_MS = 24L * 60L * 60L * 1000L        // 출발 공항 차단 시작 — 도착 24시간 전
    const val TICKET_TTL_AFTER_MS = 24L * 60L * 60L * 1000L     // 티켓 만료 — 도착 24시간 뒤

    /** 홈 국가별 홈 공항 (티켓 미등록 폴백에서 기본 차단) */
    val HOME_AIRPORTS: Map<String, List<String>> = mapOf(
        "KR" to listOf("ICN", "GMP", "PUS", "CJU"),
        "TH" to listOf("BKK", "DMK", "HKT", "CNX"),
        "JP" to listOf("NRT", "HND", "KIX"),
        "VN" to listOf("SGN", "HAN", "DAD"),
        "CN" to listOf("PVG", "SZX"),
        "HK" to listOf("HKG")
    )
    private val CODE_RE = Regex("^[A-Z]{3}$")

    fun decide(codeRaw: String, nowMs: Long, tickets: List<FlightTicket>, homeCountry: String, cc: String = ""): TriggerDecision {
        val code = codeRaw.trim().uppercase(Locale.ROOT)
        var home = homeCountry.trim().uppercase(Locale.ROOT)
        if (home.isEmpty()) home = "KR"
        val valid = tickets.filter { CODE_RE.matches(it.dep) && CODE_RE.matches(it.arr) && it.dep != it.arr && it.arrTime > 0L }
        val relevant = valid.filter { nowMs <= it.arrTime + TICKET_TTL_AFTER_MS }
        if (relevant.isNotEmpty()) {
            /* 1) 출발 공항 절대 차단 */
            for (t in relevant) {
                if (t.dep == code && nowMs >= t.arrTime - DEPART_BEFORE_MS && nowMs <= t.arrTime + ARRIVE_AFTER_MS) {
                    return TriggerDecision(false, "departure_block", t.arrTime)
                }
            }
            /* 2) 도착 공항 도착 창(-30분 ~ +6시간) */
            for (t in relevant) {
                if (t.arr == code && nowMs >= t.arrTime - ARRIVE_BEFORE_MS && nowMs <= t.arrTime + ARRIVE_AFTER_MS) {
                    return TriggerDecision(true, "arrival_window", t.arrTime)
                }
            }
            val isArr = relevant.any { it.arr == code }
            val isDep = relevant.any { it.dep == code }
            val why = when {
                isArr -> "outside_window"
                isDep -> "departure_inactive"
                else -> "not_ticket_airport"
            }
            return TriggerDecision(false, why, 0L)
        }
        /* 3) 티켓 미등록 폴백 — 홈 국가 공항은 기본 차단, 해외 공항만 보조 허용 */
        val homeList = HOME_AIRPORTS[home] ?: emptyList()
        if (homeList.contains(code)) return TriggerDecision(false, "home_airport_block", 0L)
        if (cc.isNotEmpty() && cc.uppercase(Locale.ROOT) == home) return TriggerDecision(false, "home_airport_block", 0L)
        return TriggerDecision(true, "fallback_overseas", 0L)
    }

    /** 단위 판단 함수 — JS shouldTriggerAirport(code, nowMs, tickets, homeCountry) 와 같은 이름·같은 로직 */
    fun shouldTriggerAirport(code: String, nowMs: Long, tickets: List<FlightTicket>, homeCountry: String): Boolean =
        decide(code, nowMs, tickets, homeCountry, AirportGeofenceManager.countryOf(code)).trigger
}

/**
 * v437 ✈️ 170번 — 공항 여객터미널 지오펜스 네이티브 관리
 *
 *  · 배터리 원칙: GPS 를 계속 폴링하지 않는다. 공항 17곳의 여객터미널(450m)을 GeofencingClient 에
 *    ENTER + EXIT 전이로 등록해 두고, OS 가 "터미널에 들어왔다/터미널을 빠져나갔다"고 알려 줄 때만
 *    AirportGeofenceReceiver → (티켓 필터 통과 시) window.jbAirportTaxi.onAirportExit(JSON) 로 간다.
 *  · v437: 반경 1500m → 주요 여객터미널 기준 450m (이미 택시를 탄 뒤 뜨는 문제 해결).
 *    같은 공항에 여객터미널이 여러 개면 requestId "코드#2", "코드#3" 으로 추가 등록한다.
 *  · 티켓 필터(출발·도착 공항·도착 시각)는 웹이 AndroidBridge.syncFlightTicketsJson 으로 동기화하고
 *    SharedPreferences(jb_airport_geofence) 에 PII 없이(공항 코드·도착 시각만) 저장한다.
 *  · 위치 권한은 앱 시작 시 강제로 묻지 않는다. 사용자가 설정에서 공항 도착 택시 도우미를 켤 때만
 *    MainActivity.enableAirportGeofenceFromWeb() 이 7개 국어 안내 뒤 요청한다.
 */
object AirportGeofenceManager {
    private const val TAG = "TranslatorVoice"

    /** PendingIntent requestCode — 레시버와 같은 값 */
    const val RFU = 17001
    const val PREFS = "jb_airport_geofence"
    const val KEY_TICKETS = "flight_tickets_json"
    const val KEY_HOME = "home_country"

    /** v437 — 주요 여객터미널 반경 450m (v435 1500m → 축소) */
    const val RADIUS_M = 450f

    /** 공항 17곳 — 대표(주요) 여객터미널 좌표(WGS84 · OpenStreetMap 터미널 건물 중심) · modules/v433-airport-taxi.js 와 같은 값 */
    val AIRPORTS: List<Triple<String, Double, Double>> = listOf(
        Triple("ICN", 37.44964, 126.45086), Triple("GMP", 37.56606, 126.80070),
        Triple("PUS", 35.17239, 128.94682), Triple("CJU", 33.50631, 126.49263),
        Triple("BKK", 13.69153, 100.75054), Triple("DMK", 13.92110, 100.60371),
        Triple("HKT", 8.10581, 98.30555), Triple("CNX", 18.76900, 98.96811),
        Triple("NRT", 35.76309, 140.38641), Triple("HND", 35.54577, 139.76902),
        Triple("KIX", 34.43436, 135.24495), Triple("SGN", 10.81680, 106.66433),
        Triple("HAN", 21.21858, 105.79228), Triple("DAD", 16.05623, 108.20231),
        Triple("PVG", 31.15127, 121.79769), Triple("SZX", 22.63102, 113.80673),
        Triple("HKG", 22.31386, 113.92978)
    )

    /** 공항 → 국가 코드 (홈 국가 폴백 판단용) */
    val COUNTRY: Map<String, String> = mapOf(
        "ICN" to "KR", "GMP" to "KR", "PUS" to "KR", "CJU" to "KR",
        "BKK" to "TH", "DMK" to "TH", "HKT" to "TH", "CNX" to "TH",
        "NRT" to "JP", "HND" to "JP", "KIX" to "JP",
        "SGN" to "VN", "HAN" to "VN", "DAD" to "VN",
        "PVG" to "CN", "SZX" to "CN", "HKG" to "HK"
    )

    /** 대표 터미널 외 추가 여객터미널 (requestId = 코드#2, 코드#3 …) */
    val EXTRA_TERMINALS: Map<String, List<Pair<Double, Double>>> = mapOf(
        "ICN" to listOf(37.46805 to 126.43423),
        "GMP" to listOf(37.55847 to 126.80300),
        "PUS" to listOf(35.17028 to 128.94873),
        "DMK" to listOf(13.91747 to 100.60187),
        "HKT" to listOf(8.10811 to 98.30625),
        "CNX" to listOf(18.76710 to 98.96830),
        "NRT" to listOf(35.77291 to 140.38924, 35.77836 to 140.38497),
        "HND" to listOf(35.55078 to 139.78266, 35.55275 to 139.78847),
        "KIX" to listOf(34.43886 to 135.23225),
        "SGN" to listOf(10.81390 to 106.66209, 10.81207 to 106.65369),
        "HAN" to listOf(21.21457 to 105.80268),
        "DAD" to listOf(16.05311 to 108.20277),
        "PVG" to listOf(31.15360 to 121.80593),
        "HKG" to listOf(22.31655 to 113.93852)
    )

    data class Zone(val requestId: String, val code: String, val cc: String, val lat: Double, val lng: Double)

    /** 등록할 지오펜스 전체 목록 (대표 터미널 + 추가 터미널) */
    val ZONES: List<Zone> = buildZones()

    private fun buildZones(): List<Zone> {
        val out = ArrayList<Zone>()
        for (a in AIRPORTS) {
            val code = a.first
            val cc = COUNTRY[code] ?: ""
            out.add(Zone(code, code, cc, a.second, a.third))
            val extra = EXTRA_TERMINALS[code] ?: emptyList()
            for (i in extra.indices) {
                out.add(Zone(code + "#" + (i + 2), code, cc, extra[i].first, extra[i].second))
            }
        }
        return out
    }

    fun countryOf(code: String): String = COUNTRY[code.trim().uppercase(Locale.ROOT)] ?: ""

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

    /** 공항 17곳 여객터미널 지오펜스를 ENTER + EXIT 전이로 등록한다. 위치 권한이 없으면 조용히 false (권한 창을 띄우지 않는다) */
    fun register(ctx: Context): Boolean {
        if (!hasForegroundLocation(ctx)) return false
        return try {
            val client: GeofencingClient = LocationServices.getGeofencingClient(ctx)
            val list = ZONES.map { z ->
                Geofence.Builder()
                    .setRequestId(z.requestId)
                    .setCircularRegion(z.lat, z.lng, RADIUS_M)   // v437: 450m 여객터미널 반경
                    .setTransitionTypes(Geofence.GEOFENCE_TRANSITION_ENTER or Geofence.GEOFENCE_TRANSITION_EXIT)   // v437 ENTER(도착) + EXIT(터미널 나옴)
                    .setExpirationDuration(Geofence.NEVER_EXPIRE)
                    .build()
            }
            val req = GeofencingRequest.Builder()
                .setInitialTrigger(0)   // 등록 시점에 이미 안/밖이어도 바로 울리지 않는다
                .addGeofences(list)
                .build()
            val pi = pendingIntent(ctx, true) ?: return false
            client.addGeofences(req, pi)
                .addOnSuccessListener { Log.i(TAG, "v437 공항 지오펜스 등록 완료: " + ZONES.size + "개 터미널 · 450m · ENTER+EXIT") }
                .addOnFailureListener { e -> Log.w(TAG, "v437 공항 지오펜스 등록 실패: " + e.message) }
            true
        } catch (e: SecurityException) {
            Log.w(TAG, "v437 공항 지오펜스 권한 없음: " + e.message)
            false
        } catch (t: Throwable) {
            Log.w(TAG, "v437 공항 지오펜스 등록 예외: " + t.message)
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
                    .addOnSuccessListener { Log.i(TAG, "v437 공항 지오펜스 해제 완료(PendingIntent)") }
                    .addOnFailureListener { e -> Log.w(TAG, "v437 공항 지오펜스 해제 실패: " + e.message) }
            }
            client.removeGeofences(ZONES.map { it.requestId })
                .addOnSuccessListener { Log.i(TAG, "v437 공항 지오펜스 해제 완료(목록)") }
                .addOnFailureListener { e -> Log.w(TAG, "v437 공항 지오펜스 목록 해제 실패: " + e.message) }
            true
        } catch (t: Throwable) {
            Log.w(TAG, "v437 공항 지오펜스 해제 예외: " + t.message)
            false
        }
    }

    /** 웹 토글(localStorage jb433_airport_taxi_on_v1)이 바뀌면 호출 — 켜면 등록, 끄면 해제 */
    fun onEnabledChanged(ctx: Context, enabled: Boolean): Boolean {
        return if (enabled) register(ctx) else unregister(ctx)
    }

    /* ------------------------------------------------------------------
       v437 — 항공권 티켓 저장소 (PII 제외: 공항 코드와 도착 시각만)
       ------------------------------------------------------------------ */
    fun prefs(ctx: Context): SharedPreferences = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun parseTickets(json: String): List<FlightTicket> {
        val out = ArrayList<FlightTicket>()
        try {
            if (json.isBlank()) return out
            val root = JSONObject(json)
            val arr = root.optJSONArray("tickets") ?: return out
            val codeRe = Regex("^[A-Z]{3}$")
            for (i in 0 until arr.length()) {
                val o = arr.optJSONObject(i) ?: continue
                val dep = o.optString("dep", "").trim().uppercase(Locale.ROOT)
                val arrCode = o.optString("arr", "").trim().uppercase(Locale.ROOT)
                val at = o.optLong("arrTime", 0L)
                if (!codeRe.matches(dep) || !codeRe.matches(arrCode) || dep == arrCode || at <= 0L) continue
                out.add(FlightTicket(dep, arrCode, at))
                if (out.size >= 50) break
            }
        } catch (t: Throwable) {
            Log.w(TAG, "v437 항공권 파싱 실패: " + t.message)
        }
        return out
    }

    fun loadTickets(ctx: Context): List<FlightTicket> {
        return try {
            parseTickets(prefs(ctx).getString(KEY_TICKETS, "") ?: "")
        } catch (t: Throwable) {
            emptyList()
        }
    }

    fun loadHomeCountry(ctx: Context): String {
        return try {
            val h = (prefs(ctx).getString(KEY_HOME, "KR") ?: "KR").trim().uppercase(Locale.ROOT)
            if (Regex("^[A-Z]{2,5}$").matches(h)) h else "KR"
        } catch (t: Throwable) {
            "KR"
        }
    }

    /** 웹 window.jbAirportTaxi.syncTicketsNative() → AndroidBridge.syncFlightTicketsJson(payload) */
    fun saveTickets(ctx: Context, json: String): Boolean {
        return try {
            val list = parseTickets(json)
            var home = "KR"
            try {
                val h = JSONObject(json).optString("home", "KR").trim().uppercase(Locale.ROOT)
                if (Regex("^[A-Z]{2,5}$").matches(h)) home = h
            } catch (t: Throwable) { }
            val arr = JSONArray()
            for (t in list) {
                arr.put(JSONObject().put("dep", t.dep).put("arr", t.arr).put("arrTime", t.arrTime))
            }
            prefs(ctx).edit().putString(KEY_TICKETS, arr.toString()).putString(KEY_HOME, home).apply()
            Log.i(TAG, "v437 항공권 동기화: " + list.size + "건 · home=" + home)
            true
        } catch (t: Throwable) {
            Log.w(TAG, "v437 항공권 동기화 실패: " + t.message)
            false
        }
    }
}

/**
 * v437 ✈️ 170번 — 위치 권한 안내 · 공항 알림 문구 7개 국어 (ko · en · ja · zh · th · vi · es)
 *  사용자가 설정에서 공항 도착 택시 도우미를 켤 때만 안내 뒤에 권한을 묻는다.
 *  알림(ENTER/EXIT): "공항 나오셨네요! 숙소까지 택시나 공항버스 찾아 드릴까요?" + [짐 찾았어 · 이동 수단 찾기]
 */
object AirportGeofenceTexts {
    private val T: Map<String, Array<String>> = mapOf(
        "ko" to arrayOf(
            "공항 도착 택시 도우미",
            "공항에 도착하거나 공항을 빠져나오면 저장된 숙소까지 갈 현지 택시·공항버스를 1탭으로 띄워 드려요. 이 기능을 쓰려면 앱을 쓰는 동안의 위치 권한이 필요해요. 허용할까요?",
            "화면이 꺼져 있을 때도 공항 도착·이탈을 감지하려면 위치를 ‘항상 허용’으로 설정해 주세요. 거절해도 앱을 쓰는 동안에는 그대로 동작해요.",
            "허용",
            "취소",
            "위치 권한을 허용해야 공항 도착 택시 도우미를 쓸 수 있어요",
            "공항 나오셨네요!",
            "숙소까지 택시나 공항버스 찾아 드릴까요?",
            "짐 찾았어 · 이동 수단 찾기"
        ),
        "en" to arrayOf(
            "Airport arrival taxi helper",
            "When you arrive at or leave an airport, it offers the local taxi and airport bus to your saved hotel in one tap. This feature needs location permission while you use the app. Allow it?",
            "To detect airport arrivals and exits while the screen is off, set location to Allow all the time. If you decline, it still works while the app is open.",
            "Allow",
            "Cancel",
            "Location permission is needed for the airport arrival taxi helper",
            "You’re out of the airport!",
            "Shall I find a taxi or airport bus to your hotel?",
            "Got my bags · Find transport"
        ),
        "ja" to arrayOf(
            "空港到着タクシーアシスト",
            "空港に到着したり空港を出たりすると、保存された宿泊先までの現地タクシー・空港バスをワンタップで表示します。この機能にはアプリ使用中の位置情報許可が必要です。許可しますか？",
            "画面がオフのときも空港の到着・退出を検知するには、位置情報を「常に許可」にしてください。拒否しても、アプリ使用中はそのまま動作します。",
            "許可",
            "キャンセル",
            "空港到着タクシーアシストを使うには位置情報の許可が必要です",
            "空港を出ましたね！",
            "ホテルまでのタクシーか空港バスを探しましょうか？",
            "荷物を受け取った · 交通手段を探す"
        ),
        "zh" to arrayOf(
            "机场到达打车助手",
            "到达机场或走出机场后，可一键弹出前往已保存酒店的当地出租车·机场巴士。此功能需要在使用应用时允许定位权限。是否允许？",
            "要在屏幕关闭时也能检测到达或离开机场，请将定位设为“始终允许”。即使拒绝，应用打开期间仍可正常使用。",
            "允许",
            "取消",
            "需要允许定位权限才能使用机场到达打车助手",
            "您已走出机场！",
            "要帮您找去酒店的出租车或机场巴士吗？",
            "拿到行李了 · 找交通方式"
        ),
        "th" to arrayOf(
            "ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน",
            "เมื่อถึงหรือออกจากสนามบิน จะแสดงแท็กซี่และรถบัสสนามบินไปยังโรงแรมที่บันทึกไว้ในแตะเดียว ฟีเจอร์นี้ต้องใช้สิทธิ์ตำแหน่งขณะใช้งานแอป อนุญาตไหม",
            "หากต้องการตรวจจับการถึงและออกจากสนามบินขณะหน้าจอดับ ให้ตั้งค่าตำแหน่งเป็น “อนุญาตตลอดเวลา” หากปฏิเสธ ก็ยังทำงานขณะเปิดแอปได้",
            "อนุญาต",
            "ยกเลิก",
            "ต้องอนุญาตสิทธิ์ตำแหน่งเพื่อใช้ตัวช่วยเรียกแท็กซี่เมื่อถึงสนามบิน",
            "ออกจากสนามบินแล้วนะ!",
            "ให้หาแท็กซี่หรือรถบัสสนามบินไปโรงแรมไหม?",
            "รับกระเป๋าแล้ว · หาวิธีเดินทาง"
        ),
        "vi" to arrayOf(
            "Trợ lý taxi khi đến sân bay",
            "Khi đến hoặc rời sân bay, ứng dụng sẽ hiện taxi và xe buýt sân bay tới khách sạn đã lưu chỉ với một lần chạm. Tính năng này cần quyền vị trí khi đang dùng ứng dụng. Cho phép?",
            "Để phát hiện đến và rời sân bay cả khi màn hình tắt, hãy đặt vị trí thành “Cho phép mọi lúc”. Nếu từ chối, tính năng vẫn hoạt động khi ứng dụng đang mở.",
            "Cho phép",
            "Hủy",
            "Cần quyền vị trí để dùng trợ lý taxi khi đến sân bay",
            "Bạn đã ra khỏi sân bay!",
            "Tìm taxi hay xe buýt sân bay đến khách sạn nhé?",
            "Đã lấy hành lý · Tìm phương tiện"
        ),
        "es" to arrayOf(
            "Asistente de taxi al llegar al aeropuerto",
            "Al llegar o salir de un aeropuerto, muestra el taxi local y el autobús del aeropuerto hasta tu hotel guardado con un toque. Esta función necesita permiso de ubicación mientras usas la app. ¿Permitir?",
            "Para detectar llegadas y salidas del aeropuerto con la pantalla apagada, configura la ubicación como «Permitir todo el tiempo». Si lo rechazas, seguirá funcionando con la app abierta.",
            "Permitir",
            "Cancelar",
            "Se necesita permiso de ubicación para el asistente de taxi al llegar al aeropuerto",
            "¡Ya saliste del aeropuerto!",
            "¿Te busco un taxi o un autobús del aeropuerto hasta el hotel?",
            "Ya tengo las maletas · Buscar transporte"
        )
    )

    private fun row(lang: String): Array<String> = T[lang] ?: T["ko"]!!
    fun title(lang: String): String = row(lang)[0]
    fun foreground(lang: String): String = row(lang)[1]
    fun background(lang: String): String = row(lang)[2]
    fun ok(lang: String): String = row(lang)[3]
    fun cancel(lang: String): String = row(lang)[4]
    fun denied(lang: String): String = row(lang)[5]
    /** v437 — 알림 제목 · 본문(7개 국어) · [짐 찾았어 · 이동 수단 찾기] 액션 */
    fun notifyTitle(lang: String): String = row(lang)[6]
    fun notifyBody(lang: String): String = row(lang)[7]
    fun actionBags(lang: String): String = row(lang)[8]
    fun notifyFull(lang: String): String = notifyTitle(lang) + " " + notifyBody(lang)
}
