plugins {
    id("com.android.application") version "8.9.3" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
    // ==== v348 챕터 3 BeeChat: Firebase (google-services.json 이 있을 때만 app 에서 apply / Crashlytics 스택 업로드) ====
    id("com.google.gms.google-services") version "4.6.0" apply false
    id("com.google.firebase.crashlytics") version "3.0.8" apply false
}
