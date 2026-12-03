# Reverse-engineering findings — Typewise Offline Keyboard 4.4.50

Inspection target: user-supplied APK, 85,779,585 bytes.

## Confirmed from the APK
- 7,178 archive entries.
- Nine built-in JSON layout resources: azerty, colemak, dvorak, emoji, neo2, numbers_and_special_characters, qwerty, qwertz, workman.
- QWERTY defines three variants: hexagon_legacy, hexagon, rectangle, with portrait/landscape variants.
- assets/languages.json does not list ar in available_languages.
- No assets/csv/ar.v1.bin Arabic model was found.
- DEX contains literal references to existing layout names and the keyboard_layouts resource path. A new JSON alone is not proven to become selectable.
- Capacitor config appId is ch.icoaching.ionic; appName is typewise.

## Arabic layout draft
assets/arabic_qwerty.layout.json is a separate draft based on the QWERTY resource structure and mapped to the agreed Arabic 101-style positions. It does not overwrite English QWERTY.

The B-position emits the ligature لا. Multi-codepoint output has not been verified in the actual key event pipeline.

## Not complete
- No Morphe patch module has been built.
- No DEX registry change or selector integration exists.
- No APK has been rebuilt, aligned, signed, installed, or tested on Android 16.
- Arabic prediction/correction is not available from the inspected package because no Arabic model was found.

## Next gates
1. Identify the code path that loads/enumerates layout names.
2. Determine whether the loader accepts arbitrary names or uses an allowlist.
3. Verify output of لا at runtime.
4. Implement a Morphe-compatible patch using the framework APIs, then build/sign and test.

This repository currently contains research artifacts and an unverified layout draft only. Do not install the JSON/ZIP as an APK. Preserve the original APK unchanged.
