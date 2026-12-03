# APK reverse-engineering findings — Typewise Offline Keyboard 4.4.50

Target: user-supplied APK (85,779,585 bytes). Findings reproduced by inspecting its ZIP archive and DEX string table.

## Confirmed archive facts
- 7,178 ZIP entries.
- Nine JSON files exist in `assets/keyboard_layouts/`: azerty, colemak, dvorak, emoji, neo2, numbers_and_special_characters, qwerty, qwertz, workman.
- QWERTY JSON has three variants: `hexagon_legacy`, `hexagon`, `rectangle`. Each contains portrait/landscape definitions; portrait numeric/special-key variants are also present.
- `assets/languages.json` does not list `ar` in `available_languages`.
- No `assets/csv/ar.v1.bin` Arabic language model exists in the inspected package.
- Capacitor config reports appId `ch.icoaching.ionic`, appName `typewise`.

## Native code evidence
The DEX string table contains the model namespace `ch/icoaching/wrio/keyboard/model/config/JsonConfig`, the `KeyboardLayoutType` type, and references to the keyboard layout asset directory. It contains literal resource paths for eight layout files (azerty, colemak, dvorak, emoji, numbers_and_special_characters, qwerty, qwertz, workman); the `neo2.json` asset exists in the archive but its path was not found in the DEX string table.

This does not by itself prove that the path list is an allowlist: the native loader may construct paths dynamically. However, the native layout model and loader must be examined before an added JSON file can be expected to load. The app also has a separate Ionic/JavaScript settings selector for built-in custom layouts, so adding a new choice requires understanding both the native resource loader and settings flow.

## Prototype status
`assets/arabic_qwerty.layout.json` is a separate 78 KB draft with three variants and 120 Arabic-character key entries. Structural validation passes. It has not been proven to load in the app. The `لا` key is multi-codepoint content and its actual input-event behavior is unverified.

## Remaining blockers
- No decompiled native class bodies or verified patch points yet.
- No Morphe patch module has been built.
- No DEX/native registry or JavaScript selector changes have been implemented.
- No APK rebuild, alignment, signing, installation, or Android 16 test has been performed.
- Arabic word prediction/correction is unavailable from the inspected package absent an Arabic model.

## Next implementation sequence
1. Decompile the native keyboard service and identify the code that maps `KeyboardLayoutType` to `assets/keyboard_layouts/*.json`.
2. Identify the settings-to-native bridge for choosing a layout.
3. Add a distinct Arabic layout identifier without changing the QWERTY identifier.
4. Verify all key output, including `لا`, then build a Morphe patch against the actual Morphe API and test on Android 16.

The repository currently contains research and a structural prototype only. Do not install its JSON or ZIP as an APK. Preserve the original APK.
