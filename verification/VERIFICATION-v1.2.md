# Hifjur Kids Reading v1.2 — verification log (2026-12-03)

## What v1.2 fixes
Hafiz (3 Dec ~11:47 IST): vowels (অ, আ, ...) sound mumbled/unclear in v1.1
("O aa agula andu babey voice korey", "Uccaron gula clear hoy na").
Pronunciation fix only — no UI/code changes (index.html byte-identical to v1.1).

## Diagnosis (Whisper base transcription + LPC formants, 3 Dec)
- v1.1 name files are 0.31–0.61s (avg 0.37s) single-letter blips. Whisper base
  hears 5/8 consonants as NOTHING/garbage and 7/11 vowels wrong
  (ঊ→"Poo!", ঋ→"Then gav", ও→"U.", ঔ→"oom").
- In word context the SAME voice is clear: all 11 full letter files
  transcribed correctly (অজগর, আম, ইঁদুর, ঈগল, উট, ঊষা, ঋষি, একতারা,
  ঐরাবত, ওল, ঔষধ) — so the voice is fine in words; ISOLATED single
  letters are the problem.
- 16 candidate variants tested (voice × pitch × rate × repeat):
  pitch +12/+16Hz HURTS isolated vowels; dari-repeat ("অ। অ।") makes
  2.0s files with plosive artifacts ("buh buh"); comma-repeat is clean;
  SSML IPA phoneme is broken on Edge Bengali (18.6s garbage, dropped).

## Winner
- **bn-BD-NabanitaNeural, pitch +0Hz** — Bangladeshi standard Bengali
  ("khati Bengali"); Tanishaa's bn-IN accent was part of the problem.
- **Name files (72) speak the letter TWICE**: "অ, অ" at rate −30%
  (avg 0.69s vs 0.37s). Still ONLY that letter — no word, no meaning.
- QA on the real v1.2 files (Whisper base): consonants 8/8 correct
  (ক Kukka, চ Chilchur, ট Tert, ত Toto, প Pupu, ম Mamma, শ Shishi,
  হ ho ho) vs v1.1's 3/8; vowels 7/11 good (অ, আ, ই, উ, এ, ঐ, ও);
  ABCD names 26/26 correct.
- 6 hardest letters hand-patched (verified in the final files):
  ঈ→"i i i i i" (−40% repeat), ঊ→"oo oo" (Tanishaa −30% dari-repeat —
  ONE-VOICE EXCEPTION: Nabanita renders ঊ with a spurious velar onset
  in all 5 tested variants), ঋ→"Gir Gir" (−40% doubled),
  ঔ→"e a" (−40%), ঙ→"Non, Non" (−40% doubled),
  ঢ়→"Chit Chit" (−40% triple).
- Honest trade-off: Nabanita +0Hz F0 ~220Hz vs v1.1 Tanishaa +12Hz
  ~265Hz (librosa piptrack medians) — less thin, but clarity is the
  priority now and pitch shift measurably hurts isolated vowels.

## Build
- Repo: https://github.com/hifjur9577-del/hifjur-kids-reading-apk
- Audio commit 7b008e2 + workflow-name fix c8fe0cc (HEAD for the Space pin)
- Actions run 47053346115 (audio commit): **SUCCESS** — BUILD SUCCESSFUL
  1m 5s; aapt2 badging package `live.hifjur.kidsreading`, versionCode 3,
  versionName 1.2; apksigner verify OK (debug cert SHA-256 e84e6c21…);
  MP3 count in APK = **462**; zip integrity OK.
- Actions run 47053774053 (workflow-name fix only): **SUCCESS**, same
  APK sha256 — build is reproducible.
- Runner sha256: `b9a660fe9a28860b5ddda0acea0c767302818635d6daece91c505b7760981d4c`

## APK (local)
- File: `Hifjur-Kids-Reading-v1.2.apk` (in this folder)
- Size: **7,103,429 bytes**
- SHA-256: `b9a660fe9a28860b5ddda0acea0c767302818635d6daece91c505b7760981d4c`
  (identical to the runner's sha256sum — download is intact)
- `unzip -t`: no errors. `unzip -l`: **462 MP3s** under `assets/audio/`,
  `assets/index.html` present, byte-identical to the source bundle.
- Patched files confirmed INSIDE the APK: letter-name-01 0.68s,
  letter-name-04 (ঈ patch) 0.75s, letter-name-06 (ঊ Tanishaa) 2.02s.

## Content check (before build)
- All 462 audio paths exist on disk: **0 missing, 0 orphans** (manifest
  vs disk). All 462 files decode (ffprobe duration ≥ 0.3s). Name files
  avg 0.84s (was 0.37s). Total audio 3.91 MB.
- index.html byte-identical to v1.1, which passed jsdom re-verification
  54/54 (B1 Monte Carlo 20,000 trials 0 crashes, tap/play rules,
  all 462 audio paths) — no app-logic change in v1.2, so no re-sim
  was needed; the audio-path check above covers the only change.

## NOT verified here — needs the parent agent
- **Firebase Test Lab Robo test** (no gcloud CLI on this VM; v1.1's was
  run from a cloud-browser task on the Firebase console, project
  hifjur-live-chat). Do NOT send Hafiz the v1.2 APK link until Test Lab
  passes (his test-first rule).
- **Web Space update** (subagents cannot run artifact.edit): see
  `~/workspace/hifjur-kids-reading/v1.2-space-edit-request.md` — pin
  the CDN base to commit c8fe0cc.
- No GitHub Release (gated on Hafiz confirming v1.2 works on his Vivo).
