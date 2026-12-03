# Typewise Arabic QWERTY — Android 4.4.50

A resource-only patch for **Typewise Offline Keyboard 4.4.50** (`ch.icoaching.wrio`). It reuses the built-in Workman custom-layout slot with Arabic QWERTY key positions, while preserving the original English QWERTY resource.

## Implemented
- Replaces `assets/keyboard_layouts/workman.json` with the Arabic mapping on the stock QWERTY geometry.
- Renames the visible `Workman (Pro)` option to `Arabic QWERTY (Pro)`.
- Updates the English layout hint.
- Keeps the original Pro entitlement check.
- Keeps `qwerty.json` unchanged; no DEX enum or loader-path edit is required.

| English keys | Arabic outputs |
|---|---|
| Q W E R T | ض ص ث ق ف |
| Y U I O P | غ ع ه خ ح |
| A S D F G | ش س ي ب ل |
| H J K L | ا ت ن م |
| Z X C V B | ئ ء ؤ ر لا |
| N M | ى ة |

The B key emits `لا` as a two-character string. That specific key output still needs live IME testing.

## Direct APK resource build
```bash
python tools/build_patch.py original.apk patched-unsigned.apk
```
Sign with Morphe or Android `apksigner` for a production build. The experimental APK produced during development uses a temporary self-signed JAR/v1 certificate; it is not an official release and cannot update an official install signed with a different certificate.

## Morphe patch source
The Kotlin raw-resource patch is under `patches/`. The GitHub Actions workflow **Build Morphe patch bundle** attempts to build an `.mpp` artifact. Run it from the Actions page if it has not started automatically. A successful `.mpp` build has not yet been confirmed.

## Known limitations
- The APK has no Arabic language model. Arabic character entry is provided; Arabic prediction and autocorrection are not.
- Custom layouts are Pro-gated in the original app; this patch deliberately does not bypass that gate.
- Android 16 installation, key switching, all layouts, and multi-character output have not been tested on a physical device.
- Installing an APK signed with a different key may require uninstalling the official app and can erase its local data. Back up first.

## Validation so far
- ZIP CRC check passes.
- Original QWERTY resource is byte-for-byte unchanged.
- All three QWERTY geometry variants contain the Arabic mapping.
- Both ES2015 and ES5 settings bundles pass JavaScript syntax checks.
- Experimental APK JAR/v1 signature verifies; native libraries are 4-byte aligned.
