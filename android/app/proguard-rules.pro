# MyAI ProGuard rules
# Keep Genie SDK (JNI-facing classes must not be renamed)
-keep class com.sparq.genie.** { *; }
-keepclassmembers class com.sparq.genie.** { *; }
# Keep our public classes for tests
-keep class com.sparq.myai.** { *; }
