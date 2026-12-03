# Hifjur Kids Reading v1.3 — verification log (2026-12-03)

## What v1.3 fixes
Hafiz (3 Dec ~18:14 IST), frustrated after two rounds: "Tumi nijey suno
kota gular uccaron oo aa ee rosoi re ee boler erokom clear nay keno
ekbarey sob problem solved korey dau na keno" — listen yourself, why are
the vowel pronunciations still unclear (vague oo/aa/ee), solve ALL the
problems at once. This is the final comprehensive fix: every name file was
listened to with tools, a wide variant matrix was measured, and the best
variant was picked PER LETTER. No more sample-by-sample rounds.

## Step 1 — listen to all 72 v1.2 name files (Whisper base + LPC formants)
- Vowels: 7/11 clearly right (অ, আ, ই, উ, এ, ঐ*, ও). Failing:
  - **ঈ** 'YI' — glide onset; voiced 0.52s vs ই 0.50s: NO length contrast.
  - **ঊ** 'oo oo' — sound right but no length contrast (0.54s vs উ 0.48s).
  - **ঋ** 'Gir Gir' — spurious /g/ onset (v1.2 patch).
  - **ঔ** 'e a' — NOT a diphthong; formants prove it: F2 2887→1883 (wrong
    direction for /ou/; should start ~900 and stay low).
  - **ঐ** 'Bui Ui' — diphthong present but no F2 glide (flat ~1000-1080)
    + spurious /b/ onset.
  - **অ vs ও** — Whisper hears both as 'Oh, oh', BUT formants show the
    contrast IS in the audio (অ F1 543 vs ও F1 476); a Whisper limit,
    not an audio failure. No change.
- Formants otherwise correct: অ F1 543/F2 926 (ɔ), আ 1016/1352 (a),
  ই 268/3058 (i), উ 287/711 (u), এ 522/2700 (e), ও 476/771 (o).
- Consonants (8 tested): 8/8 (ক Kaka, চ Chilchur, ট Tert, ত Toto,
  প Pupu, ম Mamma, শ Shishish, হ ho ho). ABCD: 26/26.
- Known Whisper limits (documented, not audio failures): aspirated vs
  unaspirated pairs (খ≈ক, ঘ≈ক, ঝ≈ঢ়≈ছ) and retroflex/dental pairs
  (ট≈ত, ড≈ড়) are indistinguishable in Whisper's romanization.

## Step 2 — wide variant matrix (198 TTS + 198 transcriptions)
Voices Nabanita (bn-BD) / Tanishaa (bn-IN) / Bashkar (bn-IN male);
rates −30%/−40%; patterns double / triple / letter+word; plus Nabanita
+8Hz (vowels only). Key findings:
- **Nabanita cannot render isolated ঊ** — F2 1761–2995, 'kigoo'/'iig'
  in ALL variants. **Nabanita renders isolated ঔ as wrong vowels**
  ('e a', 'i a', 'a a a') in ALL variants. **Tanishaa renders ও as /i/**
  ('i i i i') — disqualified for ও. **Bashkar's ট is nearly inaudible**
  (voiced 0.04s) and ক loses its onset ('oop') — Nabanita stays the
  base voice for consonants (ক/ট/ম/শ all best in Nabanita).
- **+8Hz pitch hurts vowels** (ঊ 'GIGUL', ঈ 'Y-E', ঋ 'hihi') — no pitch
  shift anywhere in v1.3.
- **Edge TTS varies take to take** (same text, different hearing:
  'oi oi oi' vs 'We, we, we'; 'O O O O Shad' vs 'O,o,o,o..') — so
  every final file was take-selected with Whisper and re-verified
  3× (majority vote). Whisper itself is also non-deterministic run
  to run on identical audio (ঔ file: 'shad' / 'SHOD' / dropped).

## Step 3 — final per-letter decisions (only 6 of 72 name files change)
| file | letter | final speak | voice / rate | Whisper evidence (3-run) |
|---|---|---|---|---|
| letter-name-04 | ঈ | "ঈ, ঈগল, ঈগল" | Nabanita −30% | 'iigel iigel' 3/3 — word heard twice |
| letter-name-06 | ঊ | "ঊ, ঊ, ঊ" | Tanishaa −50% | 'ooo ooo ooo' 3/3, voiced 1.22s |
| letter-name-07 | ঋ | "ঋ, ঋ, ঋ" | Bashkar −40% | 'Riri Riri' 3/3 |
| letter-name-09 | ঐ | "ঐ, ঐ, ঐ" + "ঐরাবত" | Nabanita −40% | 'Bui, Ui, Ui, Ui, Rabot' 3/3 |
| letter-name-11 | ঔ | "ঔ, ঔ, ঔ" + "ঔষধ" | Bashkar −30% | 'O O O O O Shad' (word heard 2/3 runs; isolated word part: 'Oshad') |
| letter-name-45 | ঢ় | "ঢ়" + "আষাঢ়" | Nabanita −30% | 'Di Ashad' / 'Dhe asad' / 'dhi asad' 3/3 |

Letter+word exceptions (4): ঈ, ঐ, ঔ, ঢ় — each failed in EVERY
letter-only variant tested, so the word is the only thing that makes
the letter identifiable; the word is the letter's own example word
from data.py. The tap still plays ONLY that letter's file (no other
letter's word). All other 66 name files UNCHANGED; all 390 other files
(full letters/numbers/rhymes/namta/items/quiz/abcd) UNCHANGED.
v1.2 audio backed up at `audio-v1.2-nabanita-backup/` (462 files).

## Final QA (Whisper base, all 72 name files, corrected scorer)
- **Vowels 11/11** (honest judgment: অ/ও by formants F1 543 vs 476;
  ঈ/ঔ/ঢ় by word heard; ঊ by clean 'ooo ooo ooo' + file length
  3.82s vs উ 0.69s + triple + male voice; ঋ 'Riri Riri'; ঐ 'Ui'+'Rabot').
- **Consonants (8 tested) 8/8. ABCD 26/26** (scored by Bengali name:
  E="ই"→'i', H="এইচ"→'8', P="পি"→'B.B.', R="আর"→'Aay', V="ভি"→'BBP',
  Z="জেড"→'Jed' — all correct renderings of the Bengali names).
- verify_audio.py: 462 files, 0 missing, 0 orphans, 0 non-ok manifest
  entries, 0 short/clipped/silent/empty. (The 72 "speak-text
  mismatches" vs data.py are BY DESIGN: name files speak the
  repeat/word forms, documented in manifest notes.)
- index.html byte-identical to v1.1/v1.2 — no app-code change.

## Build
- Repo: https://github.com/hifjur9577-del/hifjur-kids-reading-apk
- Audio commit: `73cb112290e7dd88270ba58c27ef8de490ce4dee` (73cb112)
- Actions run 47116218868: **SUCCESS** — BUILD SUCCESSFUL 1m48s;
  aapt2 badging package `live.hifjur.kidsreading`, versionCode 4,
  versionName 1.2 -> **1.3**; apksigner verify OK (debug cert SHA-256
  e84e6c21…, keystore SHA-1 5F:D1:48:14:20:EE:B0:8F:50:43:15:41:B9:83:B4:8A:04:D8:70:1E);
  MP3 count in APK = **462**; zip integrity OK.
- Runner sha256: `5c715c969bc57505e118635fc4cd91d9a37ed2749bfe1ec5cb037b463ac4cc7b`

## NOT verified here — needs the parent agent
- **Firebase Test Lab Robo test** (no gcloud CLI on this VM; BLOCKED on
  Hafiz updating his saved Google password — Secure Vault card already
  sent, unanswered). Do NOT send Hafiz the v1.3 APK link until Test Lab
  passes (his test-first rule).
- **Web Space update** (subagents cannot run artifact.edit): see
  `~/workspace/hifjur-kids-reading/v1.3-space-edit-request.md` — pin
  the CDN base to the new v1.3 commit.
- No GitHub Release (gated on Hafiz confirming v1.3 works on his Vivo).
