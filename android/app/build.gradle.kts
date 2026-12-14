plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.junseongwon.translatorvoice"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.junseongwon.translatorvoice"
        minSdk = 24
        targetSdk = 34
        versionCode = 102
        versionName = "1.0.2"

        // x86/x86_64 는 에뮬레이터용이라 뺀다 (APK 66MB -> 약 40MB)
        ndk {
            abiFilters += listOf("arm64-v8a", "armeabi-v7a")
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
}

dependencies {
    implementation("androidx.webkit:webkit:1.11.0")
    implementation("com.google.mlkit:translate:17.0.3")
}
