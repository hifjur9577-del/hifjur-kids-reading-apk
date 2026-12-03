# Hifjur Kids Reading — Android APK

Bengali kids learning app for Hafiz: স্বরবর্ণ, ব্যঞ্জনবর্ণ, সংখ্যা ১–১০০,
নামতা, ছড়া, ফল ও প্রাণী, রঙ, অংক — with real Bengali voice audio
(bn-BD-NabanitaNeural) for every item. Fully **offline**: the whole app
(`index.html` + 363 voice MP3s) is bundled inside the APK. No website,
no internet, no permissions needed.

- **Package:** `live.hifjur.kidsreading`
- **App name:** Hifjur Kids Reading
- **Version:** 1.2 (versionCode 3) — v1.2 pronunciation fix: bn-BD-NabanitaNeural
  voice, letter names spoken twice ("অ, অ") for clarity.
- **minSdk 21** (Android 5.0+)

## Build

Push to `main` (or run the workflow manually) and GitHub Actions builds
a debug APK: `.github/workflows/build-apk.yml` (same proven pattern as
the Hifjur Messenger / Live Chat APK repos — Temurin JDK 17, Android
platform + build-tools 34, Gradle 8.7).

The APK is signed with the committed `android/debug.keystore` — the
standard public Android debug key (alias `androiddebugkey`, password
`android`), so the SHA-1 stays stable across builds. No secrets.

## Shell

`android/app/src/main/java/live/hifjur/kidsreading/MainActivity.java`
is a minimal WebView shell following the proven Messenger pattern:

- Loads `file:///android_asset/index.html` (classic file loading, no
  ES modules) with `setAllowFileAccessFromFileURLs(true)` +
  `setAllowUniversalAccessFromFileURLs(true)`.
- JavaScript + DOM storage on; media playback without a user gesture
  so taps play audio instantly.
- Hardware acceleration on; wide viewport; zoom controls off.
- **No white flash:** the window background is the warm app gradient
  (`splash_background.xml`) and a splash overlay (icon + name +
  spinner) fades out on `onPageFinished` (8 s safety timeout).
- WebView background is the app's cream `#FFF7E6`, matching
  `index.html`'s body colour.
- Kid-friendly launcher icon: big white Bengali **অ** on a
  coral → orange → amber gradient, with legacy mipmap PNGs and an
  adaptive icon (`mipmap-anydpi-v26`).

## Assets

`android/app/src/main/assets/`:

- `index.html` — the single-file app (copied from
  `~/workspace/hifjur-kids-reading/`, 6-line "আম পাতা জোড়া জোড়া" version)
- `audio/` — **364 MP3s**: the bundle's 363 + one extra fix file:
  - `num-000.mp3` — "০। শূন্য।" in the same Nabanita voice. The
    maths quiz can produce a subtraction answer of 0 (e.g. ২−২),
    and the app then asks for `audio/num-000.mp3`; without it the
    answer would fall back to the device's text-to-speech, which
    usually has no Bengali voice. Added to the APK assets only —
    the source bundle still ships 363 files.

Content check (run before every build): every audio path the app can
construct from its data (letters 46, numbers 1–100, rhymes 10 + 71
lines, namta 10×10, items 30, quiz 6 = 363) exists on disk — verified
with a Node simulation against `index.html`'s `DATA`.
