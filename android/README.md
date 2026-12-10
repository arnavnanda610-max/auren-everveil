# Auren: Everveil for Android

The application ID is `com.everveil.auren`. The launcher requests an immersive Trusted Web Activity for the official origin. The Android launch URL carries `?source=android` to hide the website’s install prompt. The icon and splash use the official Everveil emblem.

## One-time signing setup

On your own computer install Python 3.8+, Git, GitHub CLI, and JDK 17 or later with `keytool` on PATH. Sign in with `gh auth login` as a repository administrator. From the repository root run:

```sh
python3 android/setup-signing.py
```

On Windows use `py -3 android/setup-signing.py`. If the current checkout contains private changes, review the script before running it. The hidden password prompt creates an encrypted PKCS12 recovery file in `Everveil-signing-backup` under your home directory. Keep its long password in your password manager and copy the encrypted file to an offline backup. Restore this same file for subsequent setup runs.

The setup checks the encrypted file can sign a certificate request, sends the keystore and password directly to GitHub Actions secrets, commits only the public Digital Asset Links statement, and starts the release workflow. Production must serve the statement before the signed download becomes available. For subsequent releases run the Everveil Android workflow from the main branch. Download the artifact ending in `-signed`.

The 1.0.2 preview used a runner-generated debug signing key. An installation signed with that key cannot accept the new signer as an ordinary update. Keep the working preview until the first signed APK is ready, and preserve any local app data before switching. Future releases should use the permanent key and increment the version code.

On a device with a TWA-capable browser, launch from the app icon and check the first splash, the immersive reader, and the hidden install button. On Android 12+ use `adb shell pm verify-app-links --re-verify com.everveil.auren` and then `adb shell pm get-app-links com.everveil.auren` to inspect domain verification.
