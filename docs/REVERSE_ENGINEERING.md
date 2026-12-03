# Reverse-engineering findings — Typewise Offline Keyboard 4.4.50

Inspection target: user-supplied APK, 85,779,585 bytes.

## Confirmed from the APK
- 7,178 archive entries.
- Nine built-in JSON layout resources: azerty, colemak, dvorak, emoji, neo2, numbers_and_special_characters, qwerty, qwertz, workman.
- QWERTY defines three variants: hexagon_legacy, hexagon, rectangle.
- `assets/languages.json` does not list `ar`.
- No `assets/csv/ar.v1.bin` Arabic model was found.
- DEX contains the built-in layout resource paths, including Workman.
- Package name is `ch.icoaching.wrio`; version name is `4.4.50`.

## Implemented workaround
The app already knows the `workman` custom-layout identifier and resource path. The patch uses that supported slot instead of inventing a new DEX enum:
1. Clone the stock `qwerty.json` layout structure and geometry.
2. Replace only alphabetic `content` and `tap` values with the agreed Arabic mapping.
3. Write the Arabic resource to `assets/keyboard_layouts/workman.json`.
4. Rename the settings UI label in both ES2015 and ES5 bundles to `Arabic QWERTY (Pro)`.
5. Update the English layout hint.
6. Preserve the original Pro entitlement check.

The original `qwerty.json` remains byte-for-byte unchanged. This is a resource-slot workaround, not a new language pack.

## Mapping
`q ض, w ص, e ث, r ق, t ف, y غ, u ع, i ه, o خ, p ح, a ش, s س, d ي, f ب, g ل, h ا, j ت, k ن, l م, z ئ, x ء, c ؤ, v ر, b لا, n ى, m ة`.

The B-position emits the two-codepoint string `لا`; runtime handling has not yet been confirmed.

## Validation
- Direct patched APK built from the supplied APK.
- ZIP CRC check passes.
- Original QWERTY resource is unchanged.
- All three layout geometry variants contain the Arabic mapping.
- ES2015 and ES5 modified bundles pass Node syntax checks.
- Test APK JAR/v1 signature verifies; stored native libraries are 4-byte aligned.
- No Android 16 device install or live IME test has been performed.
- No successful Morphe `.mpp` build has yet been confirmed.

## Limitations
- No Arabic language model was found, so prediction/autocorrection remains unavailable.
- The app's Pro gate for custom layouts is preserved.
- The experimental APK uses a temporary self-signed v1 certificate. It is not suitable as a production update over the official package.
