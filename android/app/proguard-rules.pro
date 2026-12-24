# ML Kit / WebView 기본 규칙만 사용한다 (minify 미사용)
-keepattributes JavascriptInterface
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}

# ==== v348 챕터 3 BeeChat — 난독화(isMinifyEnabled=true) 대비 keep 규칙 (현재 release 는 minify off · 활성화 전 정적 점검용) ====
#  · WebView JS 다리: @JavascriptInterface 메서드는 이름이 그대로 남아야 한다 (index.html 이 이름으로 호출)
-keepattributes *Annotation*, JavascriptInterface, InnerClasses, EnclosingMethod, Signature
-keepclassmembers class com.junseongwon.translatorvoice.MainActivity$JsBridge {
    @android.webkit.JavascriptInterface <methods>;
}
-keep class com.junseongwon.translatorvoice.MainActivity$JsBridge { *; }
#  · BeeChat 네이티브 (FCM · Firebase Auth · Credential Manager · WebRTC · 알림)
-keep class com.junseongwon.translatorvoice.BeeChat* { *; }
-keep class com.junseongwon.translatorvoice.FlightAlertWorker { *; }
-keep class com.junseongwon.translatorvoice.EarphoneForegroundService { *; }
-keep class com.junseongwon.translatorvoice.FloatingBubbleService { *; }
-keep class com.junseongwon.translatorvoice.FloatingBubbleRestoreReceiver { *; }
-keep class com.junseongwon.translatorvoice.QuickTranslateWidget { *; }
-keep class com.junseongwon.translatorvoice.WidgetMiniTranslateActivity { *; }
-keep class com.junseongwon.translatorvoice.WhisperEngine { *; }
-keep class com.junseongwon.translatorvoice.WhisperSpeech { *; }
-keep class com.junseongwon.translatorvoice.DeepgramSpeech { *; }
-keep class com.junseongwon.translatorvoice.YoutubeAudioCaptureService { *; }
#  · whisper.cpp JNI — native 메서드와 선언 클래스 이름 유지
-keepclasseswithmembernames,includedescriptorclasses class * {
    native <methods>;
}
#  · ML Kit (텍스트 인식 · 번역 · 바코드) — 동적 로딩·반사 사용
-keep class com.google.mlkit.** { *; }
-keep class com.google.android.gms.internal.mlkit_** { *; }
-dontwarn com.google.mlkit.**
#  · Firebase / Play Services / Credential Manager
-keep class com.google.firebase.** { *; }
-keep class com.google.android.gms.** { *; }
-keep class androidx.credentials.** { *; }
-dontwarn com.google.firebase.**
#  · WebRTC
-keep class org.webrtc.** { *; }
-dontwarn org.webrtc.**
#  · Kotlin coroutines (BeeChatFirebaseAuth Google 로그인)
-keepclassmembers class kotlinx.coroutines.** { volatile <fields>; }
-dontwarn kotlinx.coroutines.**
#  · OkHttp (Deepgram) — 경고만 정리
-dontwarn okhttp3.**
-dontwarn okio.**
