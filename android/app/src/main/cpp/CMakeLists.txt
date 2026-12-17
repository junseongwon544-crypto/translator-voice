# whisper.cpp (Whisper base) 를 안드로이드 arm64 로 빌드해 JNI 한 겹으로 감싼다.
#
#   libwhisper_jni.so  =  whisper_jni.cpp + whisper.cpp(정적) + ggml(정적)
#
# 모델(ggml-base-q5_1.bin, 약 57MB)은 APK assets/models/ 에 번들되어
# 첫 실행 때 filesDir/models/ 로 복사된 뒤 whisper_init_from_file 로 열린다.
cmake_minimum_required(VERSION 3.22.1)
project(whisper_jni C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Gradle 은 Debug APK 라도 네이티브는 릴리스 최적화(심볼 없이)로 만든다
if (NOT CMAKE_BUILD_TYPE STREQUAL "Release")
    set(CMAKE_BUILD_TYPE Release CACHE STRING "" FORCE)
endif()
set(CMAKE_C_FLAGS_RELEASE   "-O2 -DNDEBUG -g0")
set(CMAKE_CXX_FLAGS_RELEASE "-O2 -DNDEBUG -g0")

# whisper.cpp 는 예제·테스트·서버 없이 라이브러리만 만든다
set(WHISPER_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(WHISPER_BUILD_TESTS    OFF CACHE BOOL "" FORCE)
set(WHISPER_BUILD_SERVER   OFF CACHE BOOL "" FORCE)

# ggml: 안드로이드에서는 OpenMP·네이티브 튜닝 없이, 정적 라이브러리로
set(GGML_OPENMP        OFF CACHE BOOL "" FORCE)
set(GGML_CCACHE        OFF CACHE BOOL "" FORCE)
set(GGML_NATIVE        OFF CACHE BOOL "" FORCE)
set(GGML_ALL_WARNINGS  OFF CACHE BOOL "" FORCE)
set(GGML_STATIC        ON  CACHE BOOL "" FORCE)
set(BUILD_SHARED_LIBS  OFF CACHE BOOL "" FORCE)

add_subdirectory(whisper.cpp)

add_library(whisper_jni SHARED whisper_jni.cpp)

target_include_directories(whisper_jni PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/whisper.cpp/include
        ${CMAKE_CURRENT_SOURCE_DIR}/whisper.cpp/ggml/include)

target_link_libraries(whisper_jni PRIVATE whisper log)
# Google Play(2025-11~) 16KB 페이지 크기 지원 — Android 15+ 기기에서 native 라이브러리 로드에 필요
target_link_options(whisper_jni PRIVATE -Wl,--gc-sections -Wl,-s -Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384)

# 릴리스 최적화 (디버그 APK 지만 네이티브는 -O2 로)
target_compile_options(whisper_jni PRIVATE -O2 -fvisibility=hidden -ffunction-sections -fdata-sections)
