# Typewise Arabic QWERTY — Android 4.4.50

A resource-only patch for **Typewise Offline Keyboard 4.4.50** (`ch.icoaching.wrio`). It uses the built-in custom Workman resource slot as the Arabic QWERTY layout, while leaving the stock QWERTY resource untouched.

## What the patch changes
- Replaces `assets/keyboard_layouts/workman.json` with an Arabic mapping on the original QWERTY geometry.
- Renames the visible `Workman (Pro)` choice to `Arabic QWERTY (Pro)`.
- Updates the English key-layout hint.
- Does **not** change the existing Pro entitlement check or the original QWERTY layout.
- Keeps the built-in layout identifier `workman`, so the app's existing loader and native enum can resolve it without DEX edits.

Arabic key mapping:

| English key | Arabic output | English key | Arabic output |
|---|---|---|---|
| Q W E R T | ض ص ث ق ف | Y U I O P | غ ع ه خ ح |
| A S D F G | ش س ي ب ل | H J K L | ا ت ن م |
| Z X C V B | ئ ء ؤ ر لا | N M | ى ة |

The `B` key emits the two-character string `لا`; this requires runtime confirmation on the target keyboard engine.

## Build a direct APK
```bash
python tools/build_patch.py /path/to/Typewise_Offline_Keyboard_v4.4.50.apk /path/to/Typewise-Arabic-unsigned.apk
```

The generated APK must be signed before installation. For a production Android 16 build, use Morphe Desktop/Manager or Android `apksigner` so the output receives modern APK signing and alignment.

## Build the Morphe patch bundle
The GitHub Actions workflow **Build Morphe patch bundle** builds the `.mpp` artifact from `patches/`. It runs on pushes affecting patch sources or by manual workflow dispatch. The source targets package `ch.icoaching.wrio`, version `4.4.50`.

The patch bundle is not yet certified against a live device. After it builds, apply it to the exact original APK with Morphe and test:
1. Select **Arabic QWERTY (Pro)** under Settings → Advanced → Key Layout.
2. Confirm English QWERTY remains available and unchanged.
3. Test all letters, punctuation, landscape mode, number/symbol layers, shift, delete, space, and the `لا` key.
4. Confirm keyboard switching and Android 16 input method behavior.

## Installation caution
A patched APK is signed with a different certificate from the official release. Android will not install it as an update over the official app with a different signing key. Back up app data first; installing a separately signed APK may require uninstalling the original and can erase its local data. Keep the original APK so you can restore it.

## Verification status
- Archive-level resource patch: built and CRC-checked.
- Stock QWERTY resource: verified unchanged.
- Arabic mapping: 160 letter-value substitutions across all QWERTY layout variants.
- APK signature: experimental v1 signature verified with `jarsigner` only.
- Android 16 installation and live typing: **not yet device-tested**.
- Morphe `.mpp`: source and CI workflow added; bundle build must pass before treating the Morphe module as ready.
