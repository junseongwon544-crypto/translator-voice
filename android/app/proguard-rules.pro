# ML Kit / WebView 기본 규칙만 사용한다 (minify 미사용)
-keepattributes JavascriptInterface
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}
