plugins {
    id("com.android.application")
}

android {
    namespace = "com.hank.watchface.pixelexpedition"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.hank.watchface.pixelexpedition"
        minSdk = 35
        targetSdk = 35
        versionCode = 14
        versionName = "1.0.14"
    }

    signingConfigs {
        getByName("debug") {
            val fixedKeystore = rootProject.file("ci-debug.keystore")
            if (fixedKeystore.exists()) {
                storeFile = fixedKeystore
                storePassword = "android"
                keyAlias = "androiddebugkey"
                keyPassword = "android"
            }
        }
    }

    buildTypes {
        debug {
            isMinifyEnabled = false
            isShrinkResources = false
        }
        release {
            isMinifyEnabled = false
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
