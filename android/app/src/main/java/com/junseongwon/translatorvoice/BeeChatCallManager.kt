package com.junseongwon.translatorvoice

import android.content.Context
import android.media.AudioManager
import android.os.Handler
import android.os.HandlerThread
import android.util.Log
import org.json.JSONArray
import org.json.JSONObject
import org.webrtc.AudioSource
import org.webrtc.AudioTrack
import org.webrtc.DataChannel
import org.webrtc.IceCandidate
import org.webrtc.MediaConstraints
import org.webrtc.MediaStream
import org.webrtc.MediaStreamTrack
import org.webrtc.PeerConnection
import org.webrtc.PeerConnectionFactory
import org.webrtc.RtpReceiver
import org.webrtc.RtpTransceiver
import org.webrtc.SdpObserver
import org.webrtc.SessionDescription

/**
 * 챕터 3 📞 1:1 실시간 번역 통화 — WebRTC P2P 오디오 스켈레톤 (M2 초안)
 *
 *  의존성: implementation("io.github.webrtc-sdk:android:150.7871.10")   ← gradle/app-build.gradle.kts.additions.txt
 *  권한: RECORD_AUDIO · MODIFY_AUDIO_SETTINGS · INTERNET · ACCESS_NETWORK_STATE (이미 있음)
 *        + 통화 중 유지: FOREGROUND_SERVICE_MICROPHONE (있음) · BeeChatCallService (manifest 추가)
 *
 *  연결 흐름 (CHAPTER3_API_SPEC.md §4-2 그대로):
 *    발신 invite → 수신 answer → 양쪽 signal 로
 *      ① offer (SDP)  →  ② answer (SDP)  →  ③ ice (후보 여러 개)
 *    시그널 전달은 JS 가 한다:
 *      · Kotlin → JS : window.jb342CallSignal(kind, dataJson)  → JS POST /ch3/call/signal {callId, kind, data}
 *      · JS → Kotlin : AndroidNative.beechatCallSignal(kind, dataJson)   (상대가 보낸 것)
 *    WebRTC 가 P2P 로 붙으면 폴링은 끊고, 60초마다 JS 가 /ch3/call/heartbeat.
 *
 *  ICE 서버 (무료 티어):
 *    stun:stun.cloudflare.com:3478 (무료·무제한)  +  Cloudflare TURN 예비(월 1,000GB 무료, 초과 $0.05/GB)
 *    → 워커가 POST /ch3/turn 으로 내려준 iceServers 배열을 그대로 넣는다(키는 워커 시크릿에만).
 *      워커 라우트가 생기기 전에는 STUN 만으로 먼저 시험한다.
 *
 *  ⚠ 기존 음성 기능과 충돌 주의:
 *    - 통화 시작 전 반드시 Deepgram/Whisper/STT/TTS 정지 (MainActivity 의 stopRecog() · deepgramSpeech.stop() · TTS stop)
 *    - AudioManager.mode = MODE_IN_COMMUNICATION, 종료 시 MODE_NORMAL 원복
 *    - 이어폰/블루투스 라우팅은 기존 v318~v320 로직과 겹치지 않게 통화 중에는 통화 매니저가 소유한다.
 *
 *  ※ 이 파일은 아직 컴파일 검증 전 스켈레톤이다(의존성 추가 후 빌드해서 API 이름 확인).
 */
object BeeChatCallManager {
    private const val TAG = "BeeChatCall"

    enum class State { IDLE, CONNECTING, CONNECTED, FAILED, CLOSED }

    var onLocalSignal: ((kind: String, dataJson: String) -> Unit)? = null   // → JS jb342CallSignal
    var onState: ((state: String) -> Unit)? = null                          // → JS jb342CallState

    private var factory: PeerConnectionFactory? = null
    private var pc: PeerConnection? = null
    private var audioSource: AudioSource? = null
    private var localTrack: AudioTrack? = null
    private var audioManager: AudioManager? = null
    private var appContext: Context? = null

    private val rtcThread = HandlerThread("beechat-rtc").apply { start() }
    private val rtcHandler = Handler(rtcThread.looper)
    private var state: State = State.IDLE

    // ─────────────────────────────────────────────────────────────
    //  초기화 / 시작
    // ─────────────────────────────────────────────────────────────

    /** iceServersJson: 워커 /ch3/turn 응답 { iceServers:[{urls:[...], username?, credential?}] } 또는 null(STUN만) */
    fun start(ctx: Context, isCaller: Boolean, iceServersJson: String?) {
        appContext = ctx.applicationContext
        rtcHandler.post {
            try {
                closeInternal()
                initFactory(ctx.applicationContext)
                val iceServers = parseIceServers(iceServersJson)
                val cfg = PeerConnection.RTCConfiguration(iceServers).apply {
                    sdpSemantics = PeerConnection.SdpSemantics.UNIFIED_PLAN
                    continualGatheringPolicy = PeerConnection.ContinualGatheringPolicy.GATHER_CONTINUALLY
                    // v348: 최신 WebRTC-SDK 에서는 DTLS-SRTP 가 기본 강제라 enableDtlsSrtp 속성이 없다
                }
                pc = factory!!.createPeerConnection(cfg, pcObserver)
                val constraints = MediaConstraints().apply {
                    mandatory.add(MediaConstraints.KeyValuePair("googEchoCancellation", "true"))
                    mandatory.add(MediaConstraints.KeyValuePair("googNoiseSuppression", "true"))
                    mandatory.add(MediaConstraints.KeyValuePair("googAutoGainControl", "true"))
                    mandatory.add(MediaConstraints.KeyValuePair("googHighpassFilter", "true"))
                }
                audioSource = factory!!.createAudioSource(constraints)
                localTrack = factory!!.createAudioTrack("beechat_audio0", audioSource)
                pc!!.addTrack(localTrack, listOf("beechat"))
                // 통화 모드
                audioManager = (ctx.getSystemService(Context.AUDIO_SERVICE) as AudioManager).also {
                    it.mode = AudioManager.MODE_IN_COMMUNICATION
                    it.isSpeakerphoneOn = false
                }
                setState(State.CONNECTING)
                if (isCaller) createOffer()
            } catch (t: Throwable) {
                Log.w(TAG, "start 실패: ${t.message}")
                setState(State.FAILED)
            }
        }
    }

    private fun initFactory(ctx: Context) {
        if (factory != null) return
        PeerConnectionFactory.initialize(
            PeerConnectionFactory.InitializationOptions.builder(ctx).createInitializationOptions()
        )
        factory = PeerConnectionFactory.builder().createPeerConnectionFactory()
    }

    private fun parseIceServers(json: String?): List<PeerConnection.IceServer> {
        val list = ArrayList<PeerConnection.IceServer>()
        try {
            if (json.isNullOrBlank()) {
                list.add(PeerConnection.IceServer.builder("stun:stun.cloudflare.com:3478").createIceServer())
                return list
            }
            val arr = JSONObject(json).optJSONArray("iceServers") ?: JSONArray()
            for (i in 0 until arr.length()) {
                val o = arr.getJSONObject(i)
                val urls = ArrayList<String>()
                val u = o.opt("urls")
                if (u is JSONArray) for (j in 0 until u.length()) urls.add(u.getString(j))
                else if (u is String) urls.add(u)
                if (urls.isEmpty()) continue
                val b = PeerConnection.IceServer.builder(urls)
                val user = o.optString("username", "")
                val cred = o.optString("credential", "")
                if (user.isNotBlank()) b.setUsername(user)
                if (cred.isNotBlank()) b.setPassword(cred)
                list.add(b.createIceServer())
            }
        } catch (t: Throwable) { Log.w(TAG, "iceServers 파싱 실패: ${t.message}") }
        if (list.isEmpty()) list.add(PeerConnection.IceServer.builder("stun:stun.cloudflare.com:3478").createIceServer())
        return list
    }

    // ─────────────────────────────────────────────────────────────
    //  오퍼 / 응답 / 후보
    // ─────────────────────────────────────────────────────────────
    private fun createOffer() {
        val c = MediaConstraints().apply {
            mandatory.add(MediaConstraints.KeyValuePair("OfferToReceiveAudio", "true"))
            mandatory.add(MediaConstraints.KeyValuePair("OfferToReceiveVideo", "false"))
        }
        pc?.createOffer(object : SimpleSdpObserver() {
            override fun onCreateSuccess(sdp: SessionDescription?) {
                if (sdp == null) { setState(State.FAILED); return }
                pc?.setLocalDescription(SimpleSdpObserver(), sdp)
                onLocalSignal?.invoke("offer", JSONObject().put("sdp", JSONObject().put("type", sdp.type.canonicalForm()).put("sdp", sdp.description)).toString())
            }
            override fun onCreateFailure(err: String?) { Log.w(TAG, "createOffer 실패: $err"); setState(State.FAILED) }
        }, c)
    }

    private fun createAnswer() {
        val c = MediaConstraints().apply {
            mandatory.add(MediaConstraints.KeyValuePair("OfferToReceiveAudio", "true"))
            mandatory.add(MediaConstraints.KeyValuePair("OfferToReceiveVideo", "false"))
        }
        pc?.createAnswer(object : SimpleSdpObserver() {
            override fun onCreateSuccess(sdp: SessionDescription?) {
                if (sdp == null) { setState(State.FAILED); return }
                pc?.setLocalDescription(SimpleSdpObserver(), sdp)
                onLocalSignal?.invoke("answer", JSONObject().put("sdp", JSONObject().put("type", sdp.type.canonicalForm()).put("sdp", sdp.description)).toString())
            }
            override fun onCreateFailure(err: String?) { Log.w(TAG, "createAnswer 실패: $err"); setState(State.FAILED) }
        }, c)
    }

    /** 상대가 보낸 시그널(kind: offer|answer|ice|bye, dataJson: data 그대로) */
    fun onRemoteSignal(kind: String, dataJson: String) {
        rtcHandler.post {
            try {
                when (kind) {
                    "offer" -> {
                        val sdp = JSONObject(dataJson).optJSONObject("sdp") ?: JSONObject(dataJson)
                        val desc = SessionDescription(SessionDescription.Type.OFFER, sdp.getString("sdp"))
                        pc?.setRemoteDescription(SimpleSdpObserver(), desc)
                        createAnswer()
                    }
                    "answer" -> {
                        val sdp = JSONObject(dataJson).optJSONObject("sdp") ?: JSONObject(dataJson)
                        val desc = SessionDescription(SessionDescription.Type.ANSWER, sdp.getString("sdp"))
                        pc?.setRemoteDescription(SimpleSdpObserver(), desc)
                    }
                    "ice" -> {
                        val o = JSONObject(dataJson)
                        val cand = IceCandidate(
                            o.optString("sdpMid", ""),
                            o.optInt("sdpMLineIndex", 0),
                            o.optString("candidate", o.optString("sdp", ""))
                        )
                        pc?.addIceCandidate(cand)
                    }
                    "bye" -> close()
                }
            } catch (t: Throwable) { Log.w(TAG, "onRemoteSignal($kind) 실패: ${t.message}") }
        }
    }

    // ─────────────────────────────────────────────────────────────
    //  소리路由 · 음소거 · 종료
    // ─────────────────────────────────────────────────────────────
    fun setMute(on: Boolean) {
        rtcHandler.post { try { localTrack?.setEnabled(!on) } catch (t: Throwable) { } }
    }

    fun setSpeaker(on: Boolean) {
        rtcHandler.post {
            try {
                audioManager?.let { am ->
                    am.mode = AudioManager.MODE_IN_COMMUNICATION
                    am.isSpeakerphoneOn = on
                }
            } catch (t: Throwable) { }
        }
    }

    fun close() {
        rtcHandler.post { closeInternal() }
    }

    private fun closeInternal() {
        try { pc?.close() } catch (t: Throwable) { }
        try { localTrack?.dispose() } catch (t: Throwable) { }
        try { audioSource?.dispose() } catch (t: Throwable) { }
        try { pc?.dispose() } catch (t: Throwable) { }
        pc = null; localTrack = null; audioSource = null
        try {
            audioManager?.let { it.mode = AudioManager.MODE_NORMAL; it.isSpeakerphoneOn = false }
        } catch (t: Throwable) { }
        audioManager = null
        if (state != State.IDLE) setState(State.CLOSED)
    }

    private fun setState(s: State) {
        if (state == s) return
        state = s
        onState?.invoke(s.name.lowercase())
    }

    // ─────────────────────────────────────────────────────────────
    //  PeerConnection observer
    // ─────────────────────────────────────────────────────────────
    private val pcObserver = object : PeerConnection.Observer {
        override fun onIceCandidate(candidate: IceCandidate?) {
            if (candidate == null) return
            val o = JSONObject()
                .put("candidate", candidate.sdp)
                .put("sdpMid", candidate.sdpMid ?: "")
                .put("sdpMLineIndex", candidate.sdpMLineIndex)
            onLocalSignal?.invoke("ice", o.toString())
        }
        override fun onIceCandidatesRemoved(candidates: Array<out IceCandidate>?) { }
        override fun onSignalingChange(newState: PeerConnection.SignalingState?) { }
        override fun onIceConnectionChange(newState: PeerConnection.IceConnectionState?) {
            when (newState) {
                PeerConnection.IceConnectionState.CONNECTED, PeerConnection.IceConnectionState.COMPLETED -> setState(State.CONNECTED)
                PeerConnection.IceConnectionState.FAILED -> setState(State.FAILED)
                PeerConnection.IceConnectionState.DISCONNECTED -> if (state == State.CONNECTED) setState(State.CONNECTING)
                else -> { }
            }
        }
        override fun onIceConnectionReceivingChange(receiving: Boolean) { }
        override fun onIceGatheringChange(newState: PeerConnection.IceGatheringState?) { }
        override fun onAddStream(stream: MediaStream?) { }
        override fun onRemoveStream(stream: MediaStream?) { }
        override fun onDataChannel(channel: DataChannel?) { }
        override fun onRenegotiationNeeded() { }
        override fun onAddTrack(receiver: RtpReceiver?, mediaStreams: Array<out MediaStream>?) { }
        override fun onTrack(transceiver: RtpTransceiver?) { }
    }

    // ─────────────────────────────────────────────────────────────
    //  SDP 콜백 기본 구현 — SimpleSdpObserver (일부 WebRTC 버전에서 미구현 메서드가 바뀔 수 있음)
    // ─────────────────────────────────────────────────────────────
    open class SimpleSdpObserver : SdpObserver {
        override fun onCreateSuccess(sdp: SessionDescription?) { }
        override fun onSetSuccess() { }
        override fun onCreateFailure(error: String?) { }
        override fun onSetFailure(error: String?) { Log.w("BeeChatCall", "SDP set 실패: $error") }
    }
}
