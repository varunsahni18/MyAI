plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.sparq.myai"
    compileSdk = 35
    ndkVersion = "29.0.14206865"

    defaultConfig {
        applicationId = "com.sparq.myai"
        minSdk = 35
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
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
        jniLibs {
            useLegacyPackaging = true
        }
    }
}

// CI privacy assertion: fail if :app ever gains INTERNET permission as a uses-permission element
tasks.register("assertNoInternet") {
    doLast {
        val manifest = file("src/main/AndroidManifest.xml")
        val text = manifest.readText()
        // Strip XML comments first, then check for the uses-permission element
        val stripped = text.replace(Regex("<!--.*?-->", RegexOption.DOT_MATCHES_ALL), "")
        require(!stripped.contains("android.permission.INTERNET")) {
            "FAIL: android.permission.INTERNET must not appear in :app AndroidManifest.xml"
        }
        println("Privacy assertion passed: no INTERNET permission in :app")
    }
}
tasks.named("preBuild") { dependsOn("assertNoInternet") }

dependencies {
    implementation(project(":genie-sdk"))
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.1")
    implementation("com.google.android.material:material:1.13.0")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.mockito:mockito-core:5.12.0")
}
