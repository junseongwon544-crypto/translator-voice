package com.junseongwon.translatorvoice

import android.app.Activity
import android.content.Context
import android.os.CancellationSignal
import android.util.Log
import androidx.credentials.CredentialManager
import androidx.credentials.CredentialManagerCallback
import androidx.credentials.GetCredentialRequest
import androidx.credentials.GetCredentialResponse
import androidx.credentials.exceptions.GetCredentialException
import com.google.android.libraries.identity.googleid.GetGoogleIdOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import com.google.firebase.FirebaseApp
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.auth.GoogleAuthProvider
import com.google.firebase.auth.PhoneAuthCredential
import com.google.firebase.auth.PhoneAuthOptions
import com.google.firebase.auth.PhoneAuthProvider
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch

/**
 * 챕터 3 🐝 BeeChat — Firebase Auth (초안 · v343 적용용)
 *   · Google 로그인: Credential Manager(GetGoogleIdOption) → Google ID 토큰 → Firebase 로그인 → Firebase ID 토큰
 *     ※ serverClientId = CH3_GOOGLE_CLIENT_ID (Google Cloud "Web client ID", google-services.json oauth_client client_type=3)
 *   · 전화 인증: PhoneAuthProvider → SMS 코드 → Firebase 로그인 → Firebase ID 토큰
 *     (워커 POST /ch3/phone/verify 가 이 Firebase ID 토큰을 accounts:lookup 으로 확인한다)
 *   · 토큰은 절대 로그로 찍지 않는다(길이만).
 *   · google-services.json 이 없어 FirebaseApp 이 초기화되지 않았으면 result(false, error="not_configured").
 *
 *  결과는 MainActivity JsBridge 가 JSON 으로 만들어 window.jb342AuthResult(json) 로 넘긴다:
 *    { ok:true, kind:"google"|"phone_start"|"phone_verify"|"token"|"signout",
 *      idToken:"…", email:"…", uid:"…", verificationId:"…", error:"…" }
 */
object BeeChatFirebaseAuth {
    private const val TAG = "BeeChatAuth"

    private fun ready(ctx: Context): Boolean =
        try { FirebaseApp.getApps(ctx).isNotEmpty() } catch (t: Throwable) { false }

    // ─────────────────────────────────────────────────────────────
    //  1) Google 로그인
    // ─────────────────────────────────────────────────────────────
    fun signInWithGoogle(
        activity: Activity,
        serverClientId: String,
        onResult: (ok: Boolean, idToken: String?, email: String?, error: String?) -> Unit
    ) {
        if (!ready(activity)) { onResult(false, null, null, "not_configured"); return }
        if (serverClientId.isBlank()) { onResult(false, null, null, "no_server_client_id"); return }
        try {
            val option = GetGoogleIdOption.Builder()
                .setFilterByAuthorizedAccounts(false)     // 처음 로그인한 계정도 고를 수 있게(전체 계정 선택)
                .setServerClientId(serverClientId)
                .setAutoSelectEnabled(false)
                .build()
            val request = GetCredentialRequest.Builder()
                .addCredentialOption(option)
                .build()
            val cm = CredentialManager.create(activity)
            // v348: androidx.credentials 1.3.0 은 suspend getCredential(context, request) 만 제공 → 코루틴으로 호출
            CoroutineScope(Dispatchers.Main).launch {
                try {
                    val result: GetCredentialResponse = cm.getCredential(activity, request)
                    try {
                        val cred = result.credential
                        if (cred is com.google.android.libraries.identity.googleid.GoogleIdTokenCredential ||
                            cred.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) {
                            val g = GoogleIdTokenCredential.createFrom(cred.data)
                            val googleIdToken = g.idToken
                            val fbCred = GoogleAuthProvider.getCredential(googleIdToken, null)
                            FirebaseAuth.getInstance().signInWithCredential(fbCred)
                                .addOnCompleteListener(activity) { t ->
                                    if (!t.isSuccessful) {
                                        onResult(false, null, null, t.exception?.message ?: "firebase_signin_failed")
                                        return@addOnCompleteListener
                                    }
                                    val u = t.result?.user
                                    u?.getIdToken(false)?.addOnCompleteListener(activity) { tt ->
                                        val tok = if (tt.isSuccessful) tt.result?.token else googleIdToken
                                        onResult(tok != null, tok, u?.email, if (tok == null) "no_token" else null)
                                    }
                                }
                        } else {
                            onResult(false, null, null, "unexpected_credential:" + cred.type)
                        }
                    } catch (t: Throwable) {
                        Log.w(TAG, "Google 결과 처리 실패: ${t.message}")
                        onResult(false, null, null, "google_parse_failed")
                    }
                } catch (e: GetCredentialException) {
                    Log.w(TAG, "Google 로그인 실패: ${e.message}")
                    onResult(false, null, null, "google_cancelled_or_failed:" + (e.message ?: e.type))
                } catch (t: Throwable) {
                    Log.w(TAG, "signInWithGoogle 예외: ${t.message}")
                    onResult(false, null, null, "google_exception:" + t.message)
                }
            }
        } catch (t: Throwable) {
            Log.w(TAG, "signInWithGoogle 예외: ${t.message}")
            onResult(false, null, null, "google_exception:" + t.message)
        }
    }

    // ─────────────────────────────────────────────────────────────
    //  2) 전화번호 인증 — SMS 코드 보내기
    //     활동(activity)이 필요하다(있으면 Play Integrity/리캡차 자동 처리, 없으면 reCAPTCHA 브라우저)
    // ─────────────────────────────────────────────────────────────
    private var verificationId: String = ""
    private var resentToken: PhoneAuthProvider.ForceResendingToken? = null

    fun startPhone(
        activity: Activity,
        phoneE164: String,
        onCodeSent: (verificationId: String) -> Unit,
        onResult: (ok: Boolean, idToken: String?, error: String?) -> Unit
    ) {
        if (!ready(activity)) { onResult(false, null, "not_configured"); return }
        val phone = normalizeToE164(phoneE164)
        if (phone == null) { onResult(false, null, "bad_phone"); return }
        try {
            val callbacks = object : PhoneAuthProvider.OnVerificationStateChangedCallbacks() {
                override fun onVerificationCompleted(credential: PhoneAuthCredential) {
                    // 테스트 번호(또는 자동 인증)면 코드 입력 없이 바로 완료된다
                    signInWithPhoneCredential(activity, credential, onResult)
                }

                override fun onVerificationFailed(e: com.google.firebase.FirebaseException) {
                    Log.w(TAG, "전화 인증 실패: ${e.message}")
                    onResult(false, null, "phone_failed:" + (e.message ?: "unknown"))
                }

                override fun onCodeSent(id: String, token: PhoneAuthProvider.ForceResendingToken) {
                    verificationId = id
                    resentToken = token
                    onCodeSent(id)
                }
            }
            val opts = PhoneAuthOptions.newBuilder(FirebaseAuth.getInstance())
                .setPhoneNumber(phone)
                .setTimeout(60L, TimeUnit.SECONDS)
                .setActivity(activity)
                .setCallbacks(callbacks)
                .apply { resentToken?.let { setForceResendingToken(it) } }
                .build()
            PhoneAuthProvider.verifyPhoneNumber(opts)
        } catch (t: Throwable) {
            Log.w(TAG, "startPhone 예외: ${t.message}")
            onResult(false, null, "phone_exception:" + t.message)
        }
    }

    /** 사용자가 받은 6자리 코드로 확인 → Firebase 로그인 → ID 토큰 */
    fun verifyPhoneCode(
        activity: Activity,
        code: String,
        onResult: (ok: Boolean, idToken: String?, error: String?) -> Unit
    ) {
        if (!ready(activity)) { onResult(false, null, "not_configured"); return }
        if (verificationId.isBlank()) { onResult(false, null, "no_verification_id"); return }
        val c = code.trim()
        if (c.length < 4) { onResult(false, null, "bad_code"); return }
        try {
            val cred = PhoneAuthProvider.getCredential(verificationId, c)
            signInWithPhoneCredential(activity, cred, onResult)
        } catch (t: Throwable) {
            Log.w(TAG, "verifyPhoneCode 예외: ${t.message}")
            onResult(false, null, "verify_exception:" + t.message)
        }
    }

    private fun signInWithPhoneCredential(
        activity: Activity,
        credential: PhoneAuthCredential,
        onResult: (ok: Boolean, idToken: String?, error: String?) -> Unit
    ) {
        FirebaseAuth.getInstance().signInWithCredential(credential)
            .addOnCompleteListener(activity) { t ->
                if (!t.isSuccessful) {
                    onResult(false, null, t.exception?.message ?: "phone_signin_failed")
                    return@addOnCompleteListener
                }
                val u = t.result?.user
                u?.getIdToken(false)?.addOnCompleteListener(activity) { tt ->
                    val tok = if (tt.isSuccessful) tt.result?.token else null
                    onResult(tok != null, tok, if (tok == null) "no_token" else null)
                }
            }
    }

    // ─────────────────────────────────────────────────────────────
    //  3) 현재 Firebase ID 토큰 / 로그아웃
    // ─────────────────────────────────────────────────────────────
    fun idToken(activity: Activity, forceRefresh: Boolean, onResult: (ok: Boolean, idToken: String?, uid: String?, email: String?, error: String?) -> Unit) {
        if (!ready(activity)) { onResult(false, null, null, null, "not_configured"); return }
        val u = try { FirebaseAuth.getInstance().currentUser } catch (t: Throwable) { null }
        if (u == null) { onResult(false, null, null, null, "no_user"); return }
        u.getIdToken(forceRefresh).addOnCompleteListener(activity) { t ->
            val tok = if (t.isSuccessful) t.result?.token else null
            onResult(tok != null, tok, u.uid, u.email, if (tok == null) (t.exception?.message ?: "no_token") else null)
        }
    }

    fun signOut(): Boolean = try {
        FirebaseAuth.getInstance().signOut(); true
    } catch (t: Throwable) { false }

    /** "010-1234-5678" / "01012345678" / "+82 10…" → E.164 (+821012345678) · 한국 번호 가정(워커 normalizePhone 과 같은 규칙) */
    fun normalizeToE164(input: String): String? {
        var s = input.trim().replace(Regex("[\\s\\-().]"), "")
        if (s.startsWith("00")) s = "+" + s.substring(2)
        if (s.startsWith("+")) {
            val d = s.substring(1).filter { it.isDigit() }
            if (d.length !in 8..15) return null
            return "+" + d
        }
        val d = s.filter { it.isDigit() }
        if (d.length !in 8..15) return null
        return if (d.startsWith("0")) "+82" + d.substring(1) else "+" + d
    }
}
