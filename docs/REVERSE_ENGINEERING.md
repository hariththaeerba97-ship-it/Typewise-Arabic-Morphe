# Reverse-engineering findings — Typewise Offline Keyboard 4.4.50

Inspection target: user-supplied APK, 85,779,585 bytes.

## Confirmed from the APK
- 7,178 archive entries.
- Nine built-in JSON layout resources: azerty, colemak, dvorak, emoji, neo2, numbers_and_special_characters, qwerty, qwertz, workman.
- QWERTY defines three variants: hexagon_legacy, hexagon, rectangle, with portrait/landscape variants.
- `assets/languages.json` does not list `ar` in `available_languages`.
- No `assets/csv/ar.v1.bin` Arabic model was found.
- DEX contains literal references to existing layout names and the `keyboard_layouts` resource path. A new JSON alone is not proven to become selectable.
- Capacitor config appId is `ch.icoaching.ionic`; appName is `typewise`.

## Arabic layout draft
`assets/arabic_qwerty.layout.json` is a separate draft based on the QWERTY resource structure and mapped to the agreed Arabic 101-style positions. It does not overwrite English QWERTY.

The B-position emits the ligature `لا`. Multi-codepoint output has not been verified in the actual key event pipeline.

## Frontend selector analysis
The packaged web bundles expose a second, independent integration gate:
- `getKeyboardLayout()` explicitly accepts `qwerty`, `qwertz`, and `azerty` in its standard path.
- Its optional custom-layout path accepts only `dvorak`, `colemak`, `neo2`, and `workman`.
- The settings UI contains the same finite list of custom layout choices. A new Arabic identifier must therefore be added to the frontend selection path as well as supplied as a resource.
- The Android DEX contains literal resource paths for eight of the nine JSON files (all except `neo2.json`); this suggests some paths may be resolved dynamically or through a different path, so the string scan is not a complete call-graph proof.

A robust patch likely needs at least: (1) the new layout JSON, (2) frontend selector/allowlist integration, and (3) verification of the native `KeyboardLayoutType`/resource loader. The minified frontend bundles are not modified yet. No claim is made that the current APK can select arbitrary JSON filenames.

## Not complete
- No Morphe patch module has been built.
- No DEX registry change or selector integration exists.
- No APK has been rebuilt, aligned, signed, installed, or tested on Android 16.
- Arabic prediction/correction is not available from the inspected package because no Arabic model was found.

## Reproducible inspection
Run:
```bash
python tools/inspect_apk.py /path/to/Typewise.apk
```
The inspector reports layout resources, Arabic language/model presence, literal DEX resource paths, frontend selector tokens, and the `getKeyboardLayout()` allowlist context. It is an inspection aid, not an APK patcher.

Preserve the original APK unchanged. This repository contains research artifacts only, not the original application.
