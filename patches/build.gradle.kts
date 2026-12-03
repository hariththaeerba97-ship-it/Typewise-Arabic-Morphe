plugins { alias(libs.plugins.animalsniffer) }

group = "iraq.typewise"

sourceSets { main { resources.srcDir("../assets") } }

patches {
    about {
        name = "Typewise Arabic QWERTY"
        description = "Arabic QWERTY custom keyboard layout for Typewise Offline 4.4.50"
        source = "https://github.com/hariththaeerba97-ship-it/Typewise-Arabic-Morphe"
        author = "Typewise Arabic community patch"
        contact = "GitHub Issues"
        website = "https://github.com/hariththaeerba97-ship-it/Typewise-Arabic-Morphe"
        license = "GPLv3"
    }
}

dependencies {
    compileOnly(libs.gson)
    signature(libs.android.api.signature) { artifact { type = "signature" } }
}

animalsniffer { sourceSets = emptyList() }
tasks { named("buildAndroid") { dependsOn("check") } }
