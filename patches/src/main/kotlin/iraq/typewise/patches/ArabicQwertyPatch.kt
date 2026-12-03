package iraq.typewise.patches

import app.morphe.patcher.patch.AppTarget
import app.morphe.patcher.patch.Compatibility
import app.morphe.patcher.patch.rawResourcePatch

// Targeted to the exact 4.4.50 offline package; do not broaden without APK inspection.
private const val OLD_LABEL = "Workman (Pro)"
private const val NEW_LABEL = "Arabic QWERTY (Pro)"

@Suppress("unused")
val arabicQwertyPatch = rawResourcePatch(
    name = "Arabic QWERTY layout",
    description = "Adds the Arabic QWERTY mapping to the existing custom-layout slot while preserving stock QWERTY.",
    default = true, // Enabled by default; still requires the app's existing Pro entitlement.
) {
    compatibleWith(
        Compatibility(
            name = "Typewise Offline Keyboard",
            packageName = "ch.icoaching.wrio",
            targets = listOf(AppTarget(version = "4.4.50")),
        ),
    )

    execute {
        val layoutStream = object {}.javaClass.getResourceAsStream("/arabic_qwerty.layout.json")
            ?: error("Embedded Arabic layout resource is missing")
        get("assets/keyboard_layouts/workman.json").writeBytes(layoutStream.use { it.readBytes() })

        listOf(
            "assets/public/5654-es2015.e705a7ffbbbc6f1fb1d7.js",
            "assets/public/5654-es5.e705a7ffbbbc6f1fb1d7.js",
        ).forEach { path ->
            val file = get(path)
            val original = file.readText(Charsets.UTF_8)
            check(original.contains(OLD_LABEL)) { "Typewise settings label not found in $path" }
            file.writeText(original.replace(OLD_LABEL, NEW_LABEL), Charsets.UTF_8)
        }

        val translations = get("assets/public/assets/i18n/en.json")
        val originalTranslations = translations.readText(Charsets.UTF_8)
        check(originalTranslations.contains("Workman")) { "English layout hint not found" }
        translations.writeText(originalTranslations.replace("Workman", "Arabic QWERTY"), Charsets.UTF_8)
    }
}
