# Hifjur Kids Reading v1.0 — verification log (2026-12-02)

## Build
- Repo: https://github.com/hifjur9577-del/hifjur-kids-reading-apk
- Actions run 46852928725 (`Build debug APK`, push to main): **SUCCESS, 1m26s**
  - https://github.com/hifjur9577-del/hifjur-kids-reading-apk/actions/runs/46852928725
- Runner checks passed: `aapt2 dump badging` → package `live.hifjur.kidsreading`,
  versionCode 1, versionName 1.0, sdkVersion 21, targetSdk 34,
  application-label "Hifjur Kids Reading"; `apksigner verify` OK
  (debug cert SHA-1 5F:D1:48:14:20:EE:B0:8F:50:43:15:41:B9:83:B4:8A:04:D8:70:1E);
  MP3 count in APK = **364**; zip integrity OK.

## APK (local)
- File: `Hifjur-Kids-Reading-v1.0.apk` (in this folder)
- Size: **7,607,868 bytes**
- SHA-256: `686845bbbf35b02d1b0524ab21bf230e8b514b1e99aad80c1066f4bcb792bb4d`
  (identical to the runner's sha256sum — download is intact)
- `unzip -l`: **364 MP3s** under `assets/audio/` (363 bundle files +
  `num-000.mp3` fix), `assets/index.html` present (45,046 bytes, identical
  to the source bundle), rhyme-06-l05/l06 present, custom launcher icon
  in all densities + adaptive icon XMLs + splash drawable present,
  `classes.dex` present. No default Android robot icon anywhere.

## Content check (before build)
- Node simulation of every audio path the app can construct from its
  `DATA` (letters 46, numbers 1–100, rhymes 10 + 71 lines, namta 10×10,
  items 30, quiz 6 = 363): **0 missing, 0 unreferenced**.
- Rhyme fix confirmed in bundle before copy: "আম পাতা জোড়া জোড়া" now
  6 lines, `rhyme-06-l05.mp3` + `rhyme-06-l06.mp3` present.
- Extra fix in APK assets only: `num-000.mp3` ("০। শূন্য।", same
  Nabanita voice, 2.93 s, mono 32 kbps) — the maths quiz can produce a
  subtraction answer of 0, which asks for this file; without it the
  answer falls back to device TTS (usually no Bengali voice).

## Headless render check (exact packaged index.html, phone 390×844)
- Screenshots in this folder: `home.png`, `numbers.png`, `rhymes.png`,
  `letter-tapped.png`.
- **0 console errors, 0 page errors, 0 failed requests.**
- All 8 nav sections render (স্বরবর্ণ, ব্যঞ্জনবর্ণ, সংখ্যা, ছড়া, নামতা,
  অংক, ফল ও প্রাণী, রঙ); 176 tiles; 10 rhyme titles; body bg cream
  #FFF7E6; **no horizontal overflow** (scrollWidth == viewport 390).
- Tap test: tapping a letter tile marks it `.playing` (audio path runs).
- Audio probe (12 files incl. rhyme-06-l05/l06, namta-7-8, num-000):
  all decode from `file://` with sane durations.
- Visual verdict: warm gradient header, big stage card, large colourful
  tiles, big tap targets — clean and kid-friendly.

## NOT verified — Firebase Test Lab Robo test (BLOCKED)
- No `gcloud`/`firebase` CLI on this VM, no service-account key anywhere
  in the workspace, `firebase-tools` configstore is empty — there are no
  Google Cloud credentials here to run Test Lab with. Downloading a
  Chromium is also policy-blocked; the sandboxed Chromium was used for
  the headless checks above instead.
- What is needed: run the Robo test from Cloud Shell / Firebase console
  (as was done for the Live Chat APK) with the APK in this folder, on a
  virtual device (e.g. MediumPhone.arm, API 30). The APK is ready and
  waiting; no rebuild needed.
- Local emulator is not an alternative here: no /dev/kvm, 1.5 CPU.
