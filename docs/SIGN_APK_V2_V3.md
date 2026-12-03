# Signing the modified Typewise APK for modern Android

The previously generated APK has a valid ZIP structure but lacks the APK Signature Scheme v2/v3 signing block. This workflow aligns and signs a release asset with Android Build Tools 35.0.0, then verifies the result with Google's apksigner.

## One-time setup

1. Create a private signing keystore on your own computer and keep it backed up. Do not commit it to this repository.
2. Add these repository Actions secrets:
   - `APK_SIGNING_KEYSTORE_BASE64`: Base64 encoding of the keystore file.
   - `APK_SIGNING_KEY_ALIAS`: alias in the keystore.
   - `APK_SIGNING_KEY_PASSWORD`: key password.
   - `APK_SIGNING_STORE_PASSWORD`: keystore password.
3. Upload `Typewise-Arabic-QWERTY-v4.4.50.apk` as an asset to a GitHub Release in this repository.

## Run

Open Actions → **Sign Typewise APK (V2/V3)** → Run workflow. Enter the release tag and exact asset filename. Download the resulting artifact from the completed workflow run.

## Important compatibility notes

- This produces a newly signed APK using your own certificate. It cannot update the original Typewise installation signed by the publisher's certificate. Keep the original app installed until you decide whether to uninstall it; uninstalling may erase local app data.
- Keep the same keystore for every future update. A different key prevents in-place updates of this modified app.
- V2/V3 signing fixes the signing-scheme deficiency only. It does not prove the app's Arabic layout works, validate the app's modified JavaScript, or guarantee installation on every HONOR/Android build. Test the artifact on the target phone.
- Never share the keystore or passwords. Anyone with them can sign updates as this modified app.
