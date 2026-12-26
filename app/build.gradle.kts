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
        versionCode = 11
        versionName = "1.0.11"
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
