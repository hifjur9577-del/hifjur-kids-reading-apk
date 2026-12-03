# -*- coding: utf-8 -*-
"""Regenerate ALL audio for Hifjur Kids Reading v1.2 — CLEAR BENGALI PRONUNCIATION.

v1.2 FIX (3 Dec 2026): Hafiz said the vowels (অ, আ, ...) sound mumbled/
unclear in v1.1 ("Uccaron gula clear hoy na"). DIAGNOSIS (Whisper base
transcription + LPC formants, 3 Dec):
- v1.1 name files are 0.31-0.61s (avg 0.37s) single-letter blips. Whisper
  base hears 5/8 consonants as NOTHING/garbage and 7/11 vowels wrong
  (ঊ->"Poo!", ঋ->"Then gav", ও->"U.", ঔ->"oom"). In word context the
  SAME voice is clear (all 11 full letter files transcribed correctly:
  অজগর, আম, ইঁদুর, ঈগল, উট, ঊষা, ঋষি, একতারা, ঐরাবত, ওল, ঔষধ) — so the
  voice is fine in words; ISOLATED single letters are the problem.
- 16 candidate variants tested (voices x pitch x rate x repeat):
  pitch +12/+16Hz HURTS isolated vowels (Nabanita +0Hz repeat 7.5/11
  correct vs +16Hz repeat 5.5/11); dari-repeat ("অ। অ।") produces
  2.0s files with plosive artifacts ("buh buh"); comma-repeat is clean.
- WINNER: bn-BD-NabanitaNeural, pitch +0Hz, name files spoken TWICE
  with a comma pause ("অ, অ") at rate -30% (avg 0.69s, consonants 7-8/8
  correct, vowels 7.5/11). Nabanita is bn-BD (Bangladeshi standard
  Bengali = Hafiz's "khati Bengali"); Tanishaa's bn-IN accent was part
  of what sounded wrong. Thinness trade-off (honest): Nabanita +0Hz
  F0 ~240Hz vs v1.1 Tanishaa +12Hz 293Hz — less thin, but clarity is
  the priority now (Hafiz's words) and +16Hz pitch on Nabanita buys
  only ~14Hz thinness while measurably hurting vowels.
- POST-GENERATION PATCH (6 hardest letters, Whisper-base verified):
  letter-name-04 ঈ -> Nabanita -40% "ঈ, ঈ" ("i i i i i");
  letter-name-06 ঊ -> Tanishaa -30% "ঊ। ঊ।" ("oo oo") — ONE-VOICE
  EXCEPTION: Nabanita renders ঊ with a spurious velar onset in all
  5 tested variants; letter-name-07 ঋ -> Nabanita -40% "ঋঋ, ঋঋ"
  ("Gir Gir"); letter-name-11 ঔ -> Nabanita -40% "ঔ, ঔ" ("e a");
  letter-name-16 ঙ -> Nabanita -40% "ঙঙ, ঙঙ" ("Non, Non");
  letter-name-45 ঢ় -> Nabanita -40% "ঢ়, ঢ়, ঢ়" ("Chit Chit").
  The patch is applied AFTER this script runs (see manifest.json
  "note" fields); re-running this script SKIPS these files because
  progress_v12.json marks them ok — the patched copies are preserved.
- Voice is now bn-BD-NabanitaNeural for EVERY file (462 total, except
  the single ঊ exception above).
- Name files (72): repeat "{X}, {X}" at -30%. All other files keep
  v1.1 texts/rates (-20% letters/rhymes/namta/items/quiz/abcd,
  -10% numbers) — only the voice changes. Filenames/layout UNCHANGED.
"""
import asyncio, json, os, re, subprocess, sys, time, random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D

VOICE = "bn-BD-NabanitaNeural"
PITCH = "+0Hz"           # v1.2 winner: no pitch shift (pitch shift hurts vowels)
VOLUME = "+0%"
RATE_SLOW = "-20%"
RATE_NUM = "-10%"
RATE_NAME = "-30%"       # v1.2: name files slower + spoken twice (comma pause)
BASE = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE, "audio")
TMP_DIR = os.path.join(BASE, ".tmp_audio_v12")
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)
PROGRESS = os.path.join(BASE, "progress_v12.json")
MANIFEST = os.path.join(BASE, "manifest.json")

# ---------------- ABCD (v1.1) — now in data.py (added by the code-fix agent).
# Use data.py as the single source of truth; abcd_speak(i) gives the speak text.
ABCD = D.ABCD

def build_jobs():
    """Each job: (fname, category, [part_texts], rate, speak_text_plain, display)."""
    jobs = []
    for i, (letter, word, emoji, meaning) in enumerate(D.LETTERS, 1):
        parts = [f"{letter}।", f"{word}।", meaning]
        jobs.append((f"letter-{i:02d}.mp3", "letter", parts, RATE_SLOW,
                     " ".join(parts), f"{letter} {word} — {meaning}"))
    for n, digit, word in D.NUM_WORDS:
        parts = [f"{digit}। {word}।"]
        jobs.append((f"num-{n:03d}.mp3", "number", parts, RATE_NUM,
                     parts[0], f"{digit} {word}"))
    # (NUM_WORDS now includes 0 -> num-000.mp3; no separate append.)
    for i, (title, text) in enumerate(D.RHYMES, 1):
        lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
        for j, line in enumerate(lines, 1):
            jobs.append((f"rhyme-{i:02d}-l{j:02d}.mp3", "rhyme-line", [line],
                         RATE_SLOW, line, f"ছড়া {title} — লাইন {j}: {line}"))
    for t in range(1, 11):
        for r in range(1, 11):
            spoken = D.namta_spoken(t, r) + "।"
            jobs.append((f"namta-{t}-{r}.mp3", "namta", [spoken], RATE_SLOW,
                         spoken, f"নামতা {D.NUM_DIGIT[t]}: {spoken}"))
    for i, (name, emoji, meaning) in enumerate(D.ITEMS, 1):
        parts = [f"{name}।", meaning]
        jobs.append((f"item-{i:02d}.mp3", "item", parts, RATE_SLOW,
                     " ".join(parts), f"{name} — {meaning}"))
    for fname, text in D.QUIZ:
        jobs.append((f"{fname}.mp3", "quiz", [text], RATE_SLOW, text, text))
    for i in range(26):
        letter, bn_name, word_en, word_bn, emoji, meaning = D.ABCD[i]
        speak = D.abcd_speak(i)
        parts = [f"{bn_name}।", f"{word_bn}।", meaning]
        jobs.append((f"abcd-{i+1:02d}.mp3", "abcd", parts, RATE_SLOW,
                     speak, f"{letter} {word_bn} — {meaning}"))
    # v1.2 name-only files (Hafiz's tap rule): tile tap speaks ONLY the
    # letter's name. v1.2 CLARITY FIX: the name is spoken TWICE with a
    # comma pause ("অ, অ") at -30% — a single 0.35s blip is unidentifiable
    # even to Whisper base (5/8 consonants heard as nothing/garbage);
    # the repeat (avg 0.69s) scores 7-8/8 consonants and 7.5/11 vowels.
    # Still ONLY that letter — no word, no meaning. Numbering pairs with
    # the full files (letter-name-NN <-> letter-NN; ক = 12, ঔ = 11).
    for i in range(46):
        letter = D.LETTERS[i][0]
        speak = f"{letter}, {letter}"
        jobs.append((f"letter-name-{i+1:02d}.mp3", "letter-name", [speak],
                     RATE_NAME, speak, f"অক্ষরের নাম: {letter}"))
    for i in range(26):
        bn_name = D.ABCD[i][1]
        speak = f"{bn_name}, {bn_name}"
        jobs.append((f"abcd-name-{i+1:02d}.mp3", "abcd-name", [speak],
                     RATE_NAME, speak,
                     f"ABCD নাম: {D.ABCD[i][0]} ({bn_name})"))
    return jobs

def build_rhyme_full_jobs():
    """Assemble full rhymes from the regenerated line wavs (500ms gaps)."""
    jobs = []
    for i, (title, text) in enumerate(D.RHYMES, 1):
        lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
        jobs.append((f"rhyme-{i:02d}.mp3", "rhyme-full", lines, title))
    return jobs

# ---------------- ffmpeg helpers ----------------
def run(cmd, timeout=120):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def ffprobe_duration(path):
    try:
        out = run(["ffprobe", "-v", "error", "-show_entries",
                   "format=duration", "-of", "csv=p=0", path])
        return float(out.stdout.strip())
    except Exception:
        return 0.0

TRIM_BOTH = ("silenceremove=start_periods=1:start_threshold=-50dB:"
             "start_silence=0.05,areverse,"
             "silenceremove=start_periods=1:start_threshold=-50dB:"
             "start_silence=0.05,areverse")

def trim_part_to_wav(src, dst):
    """Trim leading/trailing silence to ~0.05s, decode to 16-bit wav 24kHz mono."""
    r = run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", TRIM_BOTH,
             "-ar", "24000", "-ac", "1", dst])
    return r.returncode == 0 and os.path.exists(dst) and os.path.getsize(dst) > 100

def assemble(part_wavs, gap_s, dst):
    """Join wav parts with `gap_s` silence between them; final file trimmed
    to ~0.15s leading/trailing silence; encode mono 32kbps MP3."""
    n = len(part_wavs)
    if n == 0:
        return False
    filt = []
    inputs = []
    for i, p in enumerate(part_wavs):
        inputs += ["-i", p]
    # silence sources for the gaps
    for g in range(n - 1):
        inputs += ["-f", "lavfi", "-t", f"{gap_s:.2f}",
                   "-i", "anullsrc=channel_layout=mono:sample_rate=24000"]
    labels = []
    for i in range(n):
        filt.append(f"[{i}:a]aformat=sample_rates=24000:channel_layouts=mono[a{i}]")
        labels.append(f"[a{i}]")
        if i < n - 1:
            filt.append(f"[{n+i}:a]aformat=sample_rates=24000:channel_layouts=mono[s{i}]")
            labels.append(f"[s{i}]")
    filt.append(f"{''.join(labels)}concat=n={2*n-1}:v=0:a=1,"
                "silenceremove=start_periods=1:start_threshold=-50dB:"
                "start_silence=0.15,areverse,"
                "silenceremove=start_periods=1:start_threshold=-50dB:"
                "start_silence=0.15,areverse[out]")
    cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + [
        "-filter_complex", ";".join(filt), "-map", "[out]",
        "-ac", "1", "-b:a", "32k", dst]
    r = run(cmd)
    return r.returncode == 0 and os.path.exists(dst) and os.path.getsize(dst) > 100

# ---------------- TTS ----------------
async def tts_part(text, rate, path):
    """One edge-tts call with rate/pitch/volume kwargs. Retries with backoff.
    Returns (ok, error). No fallback voice — ever."""
    import edge_tts
    last_err = ""
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text, VOICE, rate=rate,
                                        pitch=PITCH, volume=VOLUME)
            await comm.save(path)
            if os.path.exists(path) and os.path.getsize(path) > 500:
                return True, ""
            last_err = "empty output"
        except Exception as e:
            last_err = str(e)[:200]
        await asyncio.sleep((1, 3, 8)[attempt] + random.uniform(0, 1))
    return False, last_err

async def do_job(sem, job, results, part_wavs):
    fname, cat, parts, rate, speak, display = job
    final = os.path.join(AUDIO_DIR, fname)
    if fname in results and results[fname].get("ok"):
        return
    async with sem:
        wavs = []
        ok, err = True, ""
        for pi, ptext in enumerate(parts):
            raw = os.path.join(TMP_DIR, f"{fname}.p{pi}.mp3")
            wav = os.path.join(TMP_DIR, f"{fname}.p{pi}.wav")
            good, e = await tts_part(ptext, rate, raw)
            if not good:
                ok, err = False, f"part {pi} TTS fail: {e}"
                break
            if not trim_part_to_wav(raw, wav):
                ok, err = False, f"part {pi} trim fail"
                break
            wavs.append(wav)
            try:
                os.remove(raw)
            except OSError:
                pass
        if ok:
            gap = 0.25  # parts trimmed to ~0.05s each end -> ~350ms effective gap
            if assemble(wavs, gap, final):
                dur = ffprobe_duration(final)
                if dur > 0.3:
                    results[fname] = {"ok": True, "engine": "edge-tts",
                                      "voice": VOICE, "rate": rate,
                                      "pitch": PITCH, "volume": VOLUME,
                                      "text": display, "speak": speak,
                                      "category": cat,
                                      "duration": round(dur, 2),
                                      "size": os.path.getsize(final)}
                    part_wavs[fname] = wavs
                    print(f"OK   {fname}  {dur:.2f}s", flush=True)
                else:
                    results[fname] = {"ok": False, "text": display,
                                      "error": f"duration too short: {dur}"}
                    print(f"FAIL {fname}  duration {dur}", flush=True)
            else:
                results[fname] = {"ok": False, "text": display,
                                  "error": "ffmpeg assemble failed"}
                print(f"FAIL {fname}  assemble", flush=True)
        else:
            results[fname] = {"ok": False, "text": display, "error": err}
            print(f"FAIL {fname}  {err}", flush=True)
        with open(PROGRESS, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
        await asyncio.sleep(0.15)

def word_count(text):
    return len(re.findall(r"[\u0980-\u09FF]+", text))

async def main():
    jobs = build_jobs()
    print(f"Total TTS jobs: {len(jobs)}", flush=True)
    results = {}
    if os.path.exists(PROGRESS):
        with open(PROGRESS, encoding="utf-8") as f:
            results = json.load(f)
    results = {k: v for k, v in results.items() if v.get("ok")}
    part_wavs = {}
    # recover part wavs for already-done line files (needed for rhyme-full)
    for fname in list(results):
        if fname.startswith("rhyme-") and "-l" in fname:
            w = [os.path.join(TMP_DIR, f"{fname}.p0.wav")]
            if os.path.exists(w[0]):
                part_wavs[fname] = w
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*(do_job(sem, j, results, part_wavs) for j in jobs))
    ok = sum(1 for v in results.values() if v.get("ok"))
    bad = [k for k, v in results.items() if not v.get("ok")]
    print(f"\nTTS DONE: {ok}/{len(jobs)} ok. Failures: {bad}", flush=True)

    # ---- rhyme-full assembly from regenerated line wavs (500ms gaps) ----
    full_jobs = build_rhyme_full_jobs()
    for fname, cat, lines, title in full_jobs:
        if fname in results and results[fname].get("ok"):
            continue
        line_files = [f"rhyme-{fname[6:8]}-l{j:02d}.mp3"
                      for j in range(1, len(lines) + 1)]
        wavs = []
        missing = [lf for lf in line_files if lf not in part_wavs]
        if missing:
            results[fname] = {"ok": False, "text": f"ছড়া: {title}",
                              "error": f"missing line wavs: {missing}"}
            print(f"FAIL {fname}  missing lines {missing}", flush=True)
            continue
        for lf in line_files:
            wavs.extend(part_wavs[lf])
        final = os.path.join(AUDIO_DIR, fname)
        speak = " ".join(lines)
        if assemble(wavs, 0.40, final):  # 0.05+0.40+0.05 -> ~500ms effective
            dur = ffprobe_duration(final)
            if dur > 0.3:
                results[fname] = {"ok": True, "engine": "edge-tts",
                                  "voice": VOICE, "rate": RATE_SLOW,
                                  "pitch": PITCH, "volume": VOLUME,
                                  "text": f"ছড়া: {title}", "speak": speak,
                                  "category": cat, "duration": round(dur, 2),
                                  "size": os.path.getsize(final)}
                print(f"OK   {fname}  {dur:.2f}s", flush=True)
            else:
                results[fname] = {"ok": False, "text": f"ছড়া: {title}",
                                  "error": f"duration too short: {dur}"}
                print(f"FAIL {fname}  duration {dur}", flush=True)
        else:
            results[fname] = {"ok": False, "text": f"ছড়া: {title}",
                              "error": "ffmpeg assemble failed"}
            print(f"FAIL {fname}  assemble", flush=True)
        with open(PROGRESS, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)

    ok = sum(1 for v in results.values() if v.get("ok"))
    bad = [k for k, v in results.items() if not v.get("ok")]
    print(f"\nALL DONE: {ok}/{len(jobs)+len(full_jobs)} ok. Failures: {bad}",
          flush=True)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    asyncio.run(main())
