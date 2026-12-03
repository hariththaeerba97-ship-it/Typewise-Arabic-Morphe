# Build the Arabic APK using only an Android phone

This workflow builds the Arabic resource patch from the ORIGINAL Typewise 4.4.50 APK and signs it with Android Build Tools V2/V3. No PC, local Java, or signing-key setup is required.

## One-time phone setup

1. Open the repository in Chrome: https://github.com/hariththaeerba97-ship-it/Typewise-Arabic-Morphe
2. Create a GitHub Release (Releases → Draft a new release).
3. Choose a tag such as `typewise-original-4.4.50`.
4. Attach the ORIGINAL APK file (not a previously patched APK). Give it the exact filename shown in the workflow input, or enter the filename you uploaded.
5. Publish the release.

## Build from the phone

1. Open the repository's Actions tab.
2. Select **Build Arabic Typewise APK (phone only)**.
3. Tap **Run workflow**.
4. Enter the release tag and exact original APK asset filename.
5. Wait for the run to finish successfully.
6. Open the completed run, scroll to Artifacts, and download `Typewise-Arabic-QWERTY-v4.4.50`.
7. Extract the ZIP on the phone and install the APK.

## Signing and reinstall warning

The workflow creates a one-time temporary signing key in the runner, signs with V1/V2/V3, verifies the signature, and deletes the key. The private key is not uploaded. Because the key is temporary, a future build will have a different certificate and cannot update this build in place.

The modified APK uses a community test certificate, not the Typewise publisher's certificate. Android will not install it as an update over the official app. Keep the official app installed until you have backed up any data and decided whether to remove it. Uninstalling can erase local app data.

## What this workflow does not prove

A successful build/sign verifies APK structure and signing, not runtime behavior. The Arabic mapping uses the existing Workman custom-layout slot and retains the original Pro entitlement. The Arabic multi-character output for B (لا), Pro availability, Android 16 installation, and the HONOR keyboard service must be tested on the actual phone. This patch does not add Arabic prediction or autocorrection.
