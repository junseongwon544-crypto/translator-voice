import java.io.File
import java.io.FileInputStream
import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.junseongwon.translatorvoice"
    compileSdk = 36
    buildToolsVersion = "36.0.0"
    ndkVersion = "26.1.10909125"

    // ==== v201: Deepgram 키는 저장소에 넣지 않는다 ====
    //   android/local.properties 의 DEEPGRAM_API_KEY=... 를 빌드할 때만 읽어 BuildConfig 에 넣는다.
    //   local.properties 는 .gitignore 에 있어 git 에는 올라가지 않는다 (파일이 없으면 빈 문자열).
    val dgPropertiesFile = rootProject.file("local.properties")
    val dgProperties = Properties()
    if (dgPropertiesFile.exists()) {
        FileInputStream(dgPropertiesFile).use { dgProperties.load(it) }
    }
    val dgKey = (dgProperties.getProperty("DEEPGRAM_API_KEY") ?: "").trim()
        .replace("\\", "\\\\")
        .replace("\"", "\\\"")

    // ==== v283: 🔐 워커 공유 앱 토큰 — android/local.properties 의 JB_APP_TOKEN=... (git 에 올리지 않는다) ====
    val jbAppToken = (dgProperties.getProperty("JB_APP_TOKEN") ?: "").trim()
        .replace("\\", "\\\\")
        .replace("\"", "\\\"")

    // ==== v367: 🐝 BeeChat Google 로그인 서버 client ID (Web OAuth client · google-services.json oauth_client client_type=3) ====
    //   local.properties 의 CH3_GOOGLE_CLIENT_ID=... (git 에 올리지 않는다) · google-services.json 이 있으면 R.string.default_web_client_id 가 우선
    val ch3GoogleClientId = (dgProperties.getProperty("CH3_GOOGLE_CLIENT_ID") ?: "").trim()
        .replace("\\", "\\\\")
        .replace("\"", "\\\"")

    defaultConfig {
        applicationId = "com.junseongwon.translatorvoice"
        minSdk = 24
        targetSdk = 36
        versionCode = 440
        versionName = "1.0.240"

        // v201: ⚡ Deepgram Nova-3 직접 마이크 — BuildConfig.DEEPGRAM_API_KEY (local.properties 에서만 읽는다)
        buildConfigField("String", "DEEPGRAM_API_KEY", "\"$dgKey\"")
        // v283: 🔐 워커 june-bee-ai 공유 앱 토큰 — 페이지가 AndroidNative.appToken() 으로 읽어 X-JB-App-Token 헤더에 넣는다
        buildConfigField("String", "JB_APP_TOKEN", "\"$jbAppToken\"")
        // v367: BeeChat Google 로그인 서버 client ID (빈 값이면 JS 가 「로그인 설정이 필요해요」 안내)
        buildConfigField("String", "CH3_GOOGLE_CLIENT_ID", "\"$ch3GoogleClientId\"")

        // whisper.cpp 는 arm64 로만 빌드한다 (갤럭시 S21 등 요즘 폰은 모두 arm64,
        // x86/x86_64 는 에뮬레이터용, armeabi-v7a 는 옛 32비트 폰용이라 뺀다)
        ndk {
            abiFilters += listOf("arm64-v8a")
        }

        externalNativeBuild {
            cmake {
                arguments += listOf(
                    "-DANDROID_PLATFORM=android-24"
                )
                cppFlags += listOf("-O2", "-fexceptions", "-frtti")
            }
        }
    }

    // v201: buildConfig 필드를 쓰려면 켜져 있어야 한다 (BuildConfig.DEEPGRAM_API_KEY)
    buildFeatures {
        buildConfig = true
    }

    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "3.22.1"
        }
    }

    // 릴리스 업로드 키스토어 (Google Play 앱 서명용 업로드 키)
    //   android/keystore.properties 에 값이 있을 때만 release 서명을 붙인다.
    //   파일이 없으면(키를 숨긴 공개 저장소 등) 안전하게 debug 서명으로 떨어뜨린다.
    val keystorePropertiesFile = rootProject.file("keystore.properties")
    val keystoreProperties = Properties()
    if (keystorePropertiesFile.exists()) {
        FileInputStream(keystorePropertiesFile).use { keystoreProperties.load(it) }
    }

    signingConfigs {
        create("release") {
            if (keystorePropertiesFile.exists()) {
                keyAlias = keystoreProperties.getProperty("keyAlias")
                keyPassword = keystoreProperties.getProperty("keyPassword")
                val storeFilePath = keystoreProperties.getProperty("storeFile")
                storeFile = if (File(storeFilePath).isAbsolute) {
                    File(storeFilePath)
                } else {
                    rootProject.file(storeFilePath)
                }
                storePassword = keystoreProperties.getProperty("storePassword")
            }
        }
        // v189: 통짜 APK 는 **폰에 이미 깔린 앱과 같은 디버그 키**(AF:D4:6B:D2…)로 서명해야
        //   앱을 지우지 않고 덮어쓰기 설치가 된다. 빌드 기계마다 홈 폴더가 달라서
        //   JB_DEBUG_KEYSTORE 환경변수 → ~/.android/debug.keystore 순서로 찾는다 (없으면 예전 그대로).
        getByName("debug") {
            val envPath = System.getenv("JB_DEBUG_KEYSTORE")
            val f = if (!envPath.isNullOrBlank()) File(envPath)
                    else File(System.getProperty("user.home") ?: "/workspace", ".android/debug.keystore")
            if (f.exists()) storeFile = f
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
            signingConfig = if (keystorePropertiesFile.exists()) {
                signingConfigs.getByName("release")
            } else {
                signingConfigs.getByName("debug")
            }
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
        // v348: Firebase 33.x/34.x 일부 모듈이 Kotlin 2.x 메타데이터로 컴파일돼 있음 → 1.9.24 에서도 읽도록 검사 완화
        freeCompilerArgs += listOf("-Xskip-metadata-version-check")
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
        jniLibs {
            // v374: Android 16KB 페이지 정렬 대응 — .so 를 압축하지 않고 16KB 정렬해 싣는다 (AGP 8.5.1+).
            //   (예전에는 useLegacyPackaging = true 로 압축해 APK 크기를 줄였으나 16KB 호환성 검사에서 불리)
            useLegacyPackaging = false
        }
    }

    // 모델 파일(57MB)을 assets 에서 압축 없이 그대로 꺼내 쓴다
    androidResources {
        noCompress += listOf("bin")
    }
}

dependencies {
    implementation("androidx.webkit:webkit:1.11.0")
    // v204: ⚡ Deepgram 실시간 WebSocket 스트리밍 (wss://api.deepgram.com/v1/listen)
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    // v202: ✈️ 출발 당일 항공편 지연·결항 알림 (15분 주기 백그라운드 조회)
    implementation("androidx.work:work-runtime:2.9.1")
    implementation("com.google.mlkit:translate:17.0.3")
    // 파파고식 사진 번역: 기기 안 글자 인식 (ML Kit Text Recognition)
    implementation("com.google.mlkit:text-recognition:16.0.1")
    implementation("com.google.mlkit:text-recognition-korean:16.0.1")
    implementation("com.google.mlkit:text-recognition-japanese:16.0.1")
    implementation("com.google.mlkit:text-recognition-chinese:16.0.1")
    // v194 🛂 입국서류 안의 QR 을 찾아 잘라 낸다 (기기 안 바코드 인식 · 모델을 앱에 품은 버전)
    implementation("com.google.mlkit:barcode-scanning:17.3.0")

    // ==== v348 챕터 3 BeeChat: Firebase BoM (auth · messaging · crashlytics) ====
    //   google-services.json 이 없으면 플러그인을 apply 하지 않으므로 런타임 Firebase 초기화만 조용히 건너뛴다
    //   (모든 Firebase 호출은 try/catch + FirebaseApp.getApps().isNotEmpty() 가드 — work/ch3-native-prep/PLAN.md)
    implementation(platform("com.google.firebase:firebase-bom:33.16.0"))   // Kotlin 1.9.24 호환 (35.3.0 은 kotlin-stdlib 2.1.21 → 메타데이터 오류 · PLAN.md 대안)
    implementation("com.google.firebase:firebase-auth")
    implementation("com.google.firebase:firebase-messaging")
    implementation("com.google.firebase:firebase-crashlytics")

    // ==== v348 Google 로그인 (Credential Manager · 1.3.0 suspend API → 코루틴) ====
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1")
    implementation("androidx.credentials:credentials:1.3.0")
    implementation("androidx.credentials:credentials-play-services-auth:1.3.0")
    implementation("com.google.android.libraries.identity.googleid:googleid:1.1.1")

    // ==== v348 홈 화면 바로가기 ShortcutManagerCompat ====
    implementation("androidx.core:core-ktx:1.13.1")

    // ==== v435 ✈️ 170번 공항 지오펜스 (GeofencingClient · Geofence · GeofencingEvent) ====
    implementation("com.google.android.gms:play-services-location:21.3.0")

    // ==== v348 1:1 번역 통화 WebRTC 스켈레톤 (BeeChatCallManager · 통화 UI 는 M2) ====
    implementation("io.github.webrtc-sdk:android:150.7871.10")
}

// v348 🐝 Firebase — google-services.json 이 저장소에 있을 때만 플러그인을 적용한다 (실값 커밋 금지 · .gitignore)
if (file("google-services.json").exists()) {
    apply(plugin = "com.google.gms.google-services")
    apply(plugin = "com.google.firebase.crashlytics")
}
