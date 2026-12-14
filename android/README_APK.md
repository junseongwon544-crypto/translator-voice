# 통역 카드 — 안드로이드 앱(APK) 프로젝트

`sites/translator-voice/index.html` (웹 페이지) 을 그대로 안에 넣고, 웹에서 안 되는 세 가지를
**핸드폰 안에서** 해 주는 안드로이드 앱입니다. 같은 `index.html` 이 웹(크롬)에서도 그대로 동작합니다.

| 기능 | 웹 (크롬) | 앱 (APK) |
| --- | --- | --- |
| 번역 | 구글 번역 → MyMemory (인터넷 필요) | **ML Kit 기기 안 번역 (언어팩 받으면 인터넷 없이)** |
| 말하기 | Web Speech (`webkitSpeechRecognition`) | **whisper.cpp (Whisper base) — 100% 기기 안 오프라인** |
| 읽어 주기 | 브라우저 TTS | **Android TextToSpeech** (블루투스 이어폰으로도 출력) |

웹 페이지는 `window.AndroidBridge` 가 있을 때만 앱 기능을 쓰고, 없으면 기존 방식 그대로입니다.

## 폴더 구조

```
android/
├─ settings.gradle.kts
├─ build.gradle.kts            AGP 8.5.2 + Kotlin 1.9.24
├─ gradle.properties
├─ README_APK.md               (이 파일)
└─ app/
   ├─ build.gradle.kts         minSdk 24 / target 34 / ML Kit translate 17.0.3
   │                           versionCode 103, ndkVersion 26.1.10909125, abiFilters arm64-v8a
   ├─ proguard-rules.pro
   └─ src/main/
      ├─ AndroidManifest.xml   INTERNET·CAMERA·RECORD_AUDIO·BLUETOOTH_CONNECT (+ FileProvider)
      ├─ assets/index.html     ← 사이트의 index.html 복사본 (빌드 때 자동으로 다시 복사)
      ├─ cpp/CMakeLists.txt    whisper.cpp + ggml + JNI 한 겹 (libwhisper_jni.so)
      ├─ cpp/whisper_jni.cpp   nativeLoad / nativeTranscribe / nativeFree / nativeLangSupported
      ├─ cpp/whisper.cpp/      whisper.cpp v1.9.6 소스 (examples·tests·GPU 백엔드 폴더는 제외)
      ├─ java/com/junseongwon/translatorvoice/
      │     MainActivity.kt    WebView + AndroidBridge(번역·음성인식·TTS·오프라인팩)
      │     WhisperEngine.kt   모델 복사·컨텍스트 1회 로드·JNI 호출
      │     WhisperSpeech.kt   AudioRecord 16kHz + VAD(무음 감지) → 한 문장씩 인식
      └─ res/values/strings.xml, res/drawable/ic_launcher.xml
```

## APK 만드는 방법 (GitHub Actions — 추천)

`gradlew` 파일은 넣지 않았습니다. 워크플로가 `gradle/actions/setup-gradle` 로 Gradle 8.9 를
받아서 `gradle assembleDebug` 를 돌리기 때문에 `gradlew` 없이도 빌드됩니다.

1. 아래 YAML 을 저장소에 `.github/workflows/build-apk.yml` 로 붙여넣습니다.
   한 번에 만들기:
   https://github.com/junseongwon544-crypto/translator-voice/new/main?filename=.github/workflows/build-apk.yml

```yaml
name: Build Debug APK

on:
  workflow_dispatch:
  push:
    branches: [main]
    paths:
      - 'index.html'
      - 'android/**'
      - '.github/workflows/build-apk.yml'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Sync web page into APK assets
        run: |
          mkdir -p android/app/src/main/assets
          cp index.html android/app/src/main/assets/index.html

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'

      - name: Set up Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.9'

      - name: Build debug APK
        working-directory: android
        run: gradle assembleDebug --no-daemon --stacktrace

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: translator-voice-debug-apk
          path: android/app/build/outputs/apk/debug/app-debug.apk
          if-no-files-found: error
```

2. 저장소 → **Actions** → `Build Debug APK` → **Run workflow**.
3. 끝나면 실행 화면 아래 **Artifacts → translator-voice-debug-apk** 를 눌러 내려받습니다.
   (zip 안에 `app-debug.apk` 가 들어 있습니다.)
4. 핸드폰에서 APK 를 열어 설치합니다. "출처를 알 수 없는 앱 설치 허용"을 한 번 켜야 합니다.

## 핸드폰에서 직접 빌드하려면

Android Studio 에서 `android/` 폴더를 열고 Run, 또는 터미널에서:

```bash
cd android
gradle assembleDebug        # 또는 Android Studio 의 gradlew
# 결과: app/build/outputs/apk/debug/app-debug.apk
```

## 음성인식 엔진: whisper.cpp (v103 부터)

안드로이드 기본 `SpeechRecognizer`(구글 오프라인 팩)는 발음이 조금만 뭉개져도 엉뚱한 단어를
받아 적었다. v103 부터는 **`whisper.cpp` + Whisper base(q5_1 양자화)** 로 바꿔서, 인터넷·구글 앱
없이 기기 안에서만 받아 적는다.

| 항목 | 내용 |
| --- | --- |
| 엔진 | whisper.cpp v1.9.6 (arm64-v8a, CPU 4스레드) |
| 모델 | `ggml-base-q5_1.bin` 59,707,625 bytes (약 57MB) — 저장소 `models/` 에 두고 Pages 로 배포 |
| 첫 실행 | GitHub Pages 에서 모델을 내려받아 `filesDir/models/` 에 저장 (와이파이 권장) |
| 이후 | mmap 한 파일이라 인터넷 없이 즉시 인식 — 100% 오프라인 |
| 녹음 | `AudioRecord` 16kHz mono PCM16 + 소리 크기(VAD)로 문장 끝 감지 (650ms 무음, 최대 15초) |
| 언어 | 페이지가 준 `ko-KR` → `ko` 두 글자로 변환, 모르는 언어는 `auto` |
| 계약 | `srStart` / `srFinal(text)` / `srError(code)` / `srEnd` — 페이지 코드는 그대로 |
| 대체 경로 | 모델을 아직 못 받았거나 네이티브 라이브러리를 못 쓰는 기기에서는 예전 `SpeechRecognizer` 로 자동 대체 |

APK 크기: **약 12.5MB** (모델 제외 — `.so` 도 압축해 넣었다). 32비트(armeabi-v7a)는 빼고
**arm64-v8a 만** 넣었다(갤럭시 S21 등 요즘 폰은 모두 arm64).

모델을 APK 안에 번들하면 69.5MB 가 되는데, 이 저장소로 올릴 수 있는 파일 크기 한도(약 64MB)를
넘어서 **모델은 `models/ggml-base-q5_1.bin` 로 따로 두고 첫 실행에 내려받는다.**
(앱은 `assets/models/` 에 모델이 있으면 그걸 먼저 쓰므로, 번들 빌드도 그대로 동작한다.)

### 로컬에서 빌드하려면 (NDK 준비)

```bash
# 1) SDK 안에 CMake 3.22.1 + NDK 26.1.10909125 설치 (한 번만)
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager "cmake;3.22.1" "ndk;26.1.10909125"

# 2) 빌드 (네이티브 빌드 때문에 3~5분)
cd android && gradle assembleDebug
```

모델을 APK 에 넣고 싶으면(권장하지 않음 — 69.5MB):

```bash
mkdir -p android/app/src/main/assets/models
curl -L -o android/app/src/main/assets/models/ggml-base-q5_1.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base-q5_1.bin
# sha256 422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898
```

## 앱에서 오프라인으로 쓰기 (한 번만 받아 두면 됨)

앱 화면 위쪽 **📥 오프라인 팩 관리** 에서 세 가지를 받아 둡니다.

| 버튼 | 받는 것 | 크기/위치 |
| --- | --- | --- |
| 번역팩 받기 | ML Kit 기기 안 번역 언어팩 (지금 대화 두 언어 + 한국어) | 언어당 약 30MB, 앱 안에 저장 |
| 음성인식 팩 설정 | 구글 오프라인 음성인식 언어 (설정 화면이 열립니다) | 구글 앱 → 음성 → 오프라인 음성인식 |
| 음성읽기 팩 설치 | TTS 음성 데이터 (설정 화면이 열립니다) | 설정 → 텍스트 음성 변환 → 음성 데이터 설치 |

- **번역**: ML Kit 이 지원하는 59개 언어는 언어팩만 받으면 인터넷 없이 됩니다.
  (태국어·베트남어·영어·일본어·중국어 등 포함. 크메르어·라오어·미얀마어처럼 ML Kit 이
  지원하지 않는 언어는 자동으로 인터넷 번역으로 넘어갑니다.)
- **음성인식**: v103 부터 whisper.cpp 모델이 APK 안에 들어 있어서, 비행기 모드에서도 말한 걸 바로
  알아듣는다(따로 받을 팩이 없다). 구글 오프라인 음성인식 팩 화면은 예전 기기용 대체 경로로만 남겨 두었다.
- **읽어 주기**: TTS 음성 데이터를 받아 두면 인터넷 없이 읽어 줍니다.

## 동작 방식 (MainActivity.kt)

- `WebViewAssetLoader` 로 `assets/index.html` 을 `https://appassets.androidplatform.net/assets/index.html`
  로 띄웁니다 (`file://` 대신 https 오리진이라 `localStorage`·`fetch` 가 정상 동작).
- `addJavascriptInterface(JsBridge(), "AndroidBridge")` — 페이지가 부르는 함수:

| JS 호출 | 하는 일 |
| --- | --- |
| `ping()` `version()` | 연결 확인 (`"ok"`) |
| `translateAvailable()` `speechAvailable()` `ttsAvailable()` `isOnline()` | 기능 확인 |
| `translate(text, from, to, reqId)` | ML Kit 번역 → `tr{reqId,text}` / `tr{reqId,error}` 이벤트 |
| `prepareModel(from,to)` `downloadModel(lang)` | 언어팩 미리 받기 → `model{state,lang,first}` 이벤트 |
| `openOfflineSpeechSettings()` | 구글 오프라인 음성인식 설정 화면 |
| `openTtsInstall()` | TTS 음성 데이터 설치 화면 |
| `speak(text, langTag)` → utteranceId | Android TTS → `ttsDone{id}` / `ttsError{id,code}` |
| `stopSpeaking()` | 읽기 중지 |
| `startListening(lang, continuous, interim)` | whisper.cpp 인식 시작 → `srStart` / `srFinal` / `srError` / `srEnd` (whisper 를 못 쓰는 기기만 예전 SpeechRecognizer) |
| `stopListening()` `cancelListening()` | 듣기 종료/취소 |
| `hasMicPermission()` `requestMicPermission()` | 마이크 권한 |

- 페이지 쪽에서는 `window.SpeechRecognition` 을 Android SpeechRecognizer 로 바꿔 끼우기 때문에,
  웹에서 쓰던 자동 대화 모드·누르고 말하기·켜놓기 코드가 앱에서도 그대로 돌아갑니다.
- 알림은 `window.__android._emit(json)` 하나로 모아서 `android:<event>` CustomEvent 로도 같이 쏩니다.

## 권한 · 카메라 (앱 안에서)

| 쓰는 곳 | 앱이 하는 일 |
| --- | --- |
| 📷 카메라 번역 · 🖼️ 사진 (`<input type="file">`) | `onShowFileChooser` → 카메라 앱(ACTION_IMAGE_CAPTURE, FileProvider 로 캐시 `cam/` 폴더 공유) 또는 시스템 사진 선택기(ACTION_OPEN_DOCUMENT)를 열어 결과를 페이지로 넘깁니다. 저장소 권한은 필요 없습니다. |
| 🤖 AI 도우미의 라이브 카메라 (`getUserMedia`) | `onPermissionRequest` 가 `RESOURCE_VIDEO_CAPTURE` / `RESOURCE_AUDIO_CAPTURE` 를 받아, 실행 중 권한(CAMERA·RECORD_AUDIO)이 없으면 먼저 물어보고 `onRequestPermissionsResult` 에서 grant/deny 로 마무리합니다. |
| 마이크(음성인식) | 첫 실행 때 RECORD_AUDIO 를 한 번 묻고, 거절하면 앱 설정 화면을 열어 줍니다. |

매니페스트에는 `CAMERA` · `RECORD_AUDIO` · `INTERNET` · `ACCESS_NETWORK_STATE` · `MODIFY_AUDIO_SETTINGS` · `BLUETOOTH(maxSdk 30)` · `BLUETOOTH_CONNECT` 가 들어 있고, 카메라·마이크는 `required="false"` 라서 없어도 설치됩니다.

## 주의

- `.github/workflows/` 는 이 저장소에 커밋하지 않았습니다 (피클 GitHub 앱 토큰에 workflows 권한이
  없어 push 가 403 이 됩니다). 워크플로 파일은 사용자가 GitHub 화면에서 직접 붙여넣습니다.
- release(서명) APK 는 없습니다. 지금은 `assembleDebug` 로 만든 debug APK 만 씁니다.
  플레이 스토어에 올리려면 keystore 서명과 AAB 빌드가 따로 필요합니다.
