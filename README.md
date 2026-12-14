# Glow English

Glow English is a British English learning app from Pre-Entry to Level 2. It keeps English Hub's existing library and adds a redesigned home, lessons, mixed quizzes, spaced flashcard review, guided voice roleplay, and a choice of two dark and two light themes.

## Run the website locally

```sh
npm test
npm run build
python3 -m http.server 8080 --directory www
```

Open `http://localhost:8080` to use the app. Open `http://localhost:8080/download.html` for the separate download website. Vercel's included config also serves `/download`. The download page does not ship inside Android or desktop. Its installer links remain disabled until `release-assets.json` is set to the reviewed release tag and lists the actual verified assets.

## Progress and speech

- Existing Bright English Hub data uses the same `brightEnglishHub2` storage key. The original modular site's `elh.v1` data remains separate and is available in **Profile → Progress and original library** on the original site origin. No automatic cross-origin migration or sync. Export progress before changing the install or origin. Do not uninstall the old app to test the preview.
- The desktop app preserves `app://english-hub` and looks for the prior `English Hub` storage folder. Progress export/import is available in both app generations using their own file formats.
- On Android, grant the microphone only when prompted for speaking. The Android or browser speech service may process audio online. Conversation and listening activities include bundled British English audio. Other dynamic lines use the device voice when available. Built-in coaching is based on guided prompts and rules; transcript matching is not pronunciation grading. Local recording playback is available where the underlying WebView/browser supports it. iPhone and iPad use the installable Safari web app, not a native App Store package. PWA installs cannot include the Android widget or a native iPhone widget.
- Android: after opening the app once, long-press your home screen and add **Glow English** from Widgets. It reads the app's actual daily XP, completed lessons and current streak. It refreshes when progress changes and periodically at the launcher/OS's schedule. The preview uses a separate package, so its widget shows preview progress only.

## Build and release

Both GitHub Actions workflows build artifacts only. They never publish a GitHub Release on their own. Review builds before release, use the same version on every platform, verify installer signatures and download links, then publish and update the standalone download site's manifest. Use release tag `v1.1.0` for the current source version. No release tag has been created by the preview work.

- **Android preview:** Node.js 22, JDK 21, Android SDK 36. Run `GLOW_NATIVE=1 npm run build`, install Capacitor core/CLI/Android 8.5.1, run `npx cap add android`, then `GLOW_PREVIEW=1 python3 scripts/native-android.py`, `npx cap sync android`, and `./gradlew assembleDebug` from `android/`. The preview APK has its own Android ID and does not overwrite older English Hub apps.
- **Android release:** the official app uses the separate package `com.glowenglish.app` and its own retained release key (GitHub secrets `GLOW_*`; encrypted backup kept by the owner). Run the Build workflow manually with `release` enabled or push a version tag. It does not upgrade the older English Hub APK, whose signing key was not retained. Never rotate this key. Store publishing is a separate process.
- **Desktop:** `npm run build && node scripts/stage-desktop.mjs`; from `desktop-app`, run `npm ci` and `npx electron-builder --linux AppImage --x64 --config electron/electron-builder.json --publish never` for Linux. The Windows and macOS jobs use their respective hosted runners; their builds are unsigned/ad-hoc unless proper platform signing and notarisation are configured. Run installer and microphone checks on real platforms before distribution.
