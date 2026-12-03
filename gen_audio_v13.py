# -*- coding: utf-8 -*-
"""Regenerate ONLY the 6 measured-failing name files for v1.3.

Decisions (all measured with Whisper base + LPC formants, Dec 3):
- letter-name-04 ঈ: Nabanita -30% "ঈ, ঈ, ঈ ঈগল" (R4: 'i i i igal').
  Letter+word: every letter-only variant fails ('YI' glide, 'ki'/'ʃi'
  onsets, or too short to differ from ই).
- letter-name-06 ঊ: Tanishaa -40% "ঊ, ঊ, ঊ" (R2: 'ooo ooo', voiced
  1.04s = 2.2x the v1.2 উ file). Letter-only triple. Nabanita cannot
  render isolated ঊ at all (F2 1761-2995, 'kigoo'/'iig' in all variants).
- letter-name-07 ঋ: Bashkar -40% "ঋ, ঋ, ঋ" (R1: 'Riri Riri').
  Letter-only triple. Nabanita gives 'Gir'/'highi', Tanishaa 'V.V.'.
- letter-name-09 ঐ: Nabanita -40% "ঐ, ঐ, ঐ" (D: 'oi oi oi', F2 1391
  = most /i/-glide). Letter-only triple; fixes v1.2 'Bui Ui' onset.
- letter-name-11 ঔ: Bashkar -30% "ঔ, ঔ, ঔ ঔষধ" (R3: 'O O O O Shad').
  Letter+word: Nabanita renders ঔ as WRONG vowels in every variant
  ('e a'/'a a a'); letter-only Tanishaa/Bashkar collapse to /o/ (= ও).
- letter-name-45 ঢ়: Nabanita -30% "ঢ়, আষাঢ়" (I: 'dhi aashad').
  Letter+word: every letter-only variant fails ('Chit Chit' = ছ,
  'tithe' = ত, 'Jai Jai' = জ).

All other 456 files UNCHANGED (66 name files + all full/number/rhyme/
namta/item/quiz/abcd files). Same filenames/layout; tap/play rules
unchanged. Pipeline = v1.2 (trim silence, 24kHz mono, 32kbps MP3).
"""
import asyncio, json, os, random, shutil, subprocess, sys

BASE = "/home/hatch/workspace/hifjur-kids-reading"
AUDIO_DIR = os.path.join(BASE, "audio")
TMP_DIR = "/tmp/v13/gen"
os.makedirs(TMP_DIR, exist_ok=True)
MANIFEST = os.path.join(BASE, "manifest.json")
PROGRESS13 = os.path.join(BASE, "progress_v13.json")

# fname -> (voice, rate, pitch, speak, note)
TARGETS = {
    "letter-name-04.mp3": (
        "bn-BD-NabanitaNeural", "-30%", "+0Hz", "ঈ, ঈ, ঈ ঈগল",
        "v1.3 R4 letter+word (was: Nabanita -40% 'ঈ, ঈ', heard 'YI')"),
    "letter-name-06.mp3": (
        "bn-IN-TanishaaNeural", "-40%", "+0Hz", "ঊ, ঊ, ঊ",
        "v1.3 R2 triple, longest clean /u:/ 1.04s voiced (was: Tanishaa -30% dari-repeat)"),
    "letter-name-07.mp3": (
        "bn-IN-BashkarNeural", "-40%", "+0Hz", "ঋ, ঋ, ঋ",
        "v1.3 R1 triple, heard 'Riri Riri' (was: Nabanita -40% 'ঋঋ, ঋঋ', heard 'Gir Gir')"),
    "letter-name-09.mp3": (
        "bn-BD-NabanitaNeural", "-40%", "+0Hz", "ঐ, ঐ, ঐ",
        "v1.3 D triple, heard 'oi oi oi' (was: Nabanita -30% 'ঐ, ঐ', heard 'Bui Ui')"),
    "letter-name-11.mp3": (
        "bn-IN-BashkarNeural", "-30%", "+0Hz", "ঔ, ঔ, ঔ ঔষধ",
        "v1.3 R3 letter+word, heard 'O O O O Shad' (was: Nabanita -40% 'ঔ, ঔ', heard 'e a')"),
    "letter-name-45.mp3": (
        "bn-BD-NabanitaNeural", "-30%", "+0Hz", "ঢ়, আষাঢ়",
        "v1.3 I letter+word, heard 'dhi aashad' (was: Nabanita -40% triple, heard 'Chit Chit')"),
}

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
    r = run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", TRIM_BOTH,
             "-ar", "24000", "-ac", "1", dst])
    return r.returncode == 0 and os.path.exists(dst) and os.path.getsize(dst) > 100

def assemble1(wav, dst):
    r = run(["ffmpeg", "-y", "-v", "error", "-i", wav,
             "-af", ("silenceremove=start_periods=1:start_threshold=-50dB:"
                     "start_silence=0.15,areverse,"
                     "silenceremove=start_periods=1:start_threshold=-50dB:"
                     "start_silence=0.15,areverse"),
             "-ac", "1", "-b:a", "32k", dst])
    return r.returncode == 0 and os.path.exists(dst) and os.path.getsize(dst) > 100

async def tts(text, voice, rate, pitch, path):
    import edge_tts
    last = ""
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate,
                                        pitch=pitch, volume="+0%")
            await comm.save(path)
            if os.path.exists(path) and os.path.getsize(path) > 500:
                return True, ""
            last = "empty output"
        except Exception as e:
            last = str(e)[:200]
        await asyncio.sleep((1, 3, 8)[attempt] + random.uniform(0, 1))
    return False, last

async def main():
    # back up v1.2 audio first
    backup = os.path.join(BASE, "audio-v1.2-nabanita-backup")
    if not os.path.exists(backup):
        shutil.copytree(AUDIO_DIR, backup)
        print(f"backed up v1.2 audio -> {backup}", flush=True)
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    results = {}
    if os.path.exists(PROGRESS13):
        results = json.load(open(PROGRESS13, encoding="utf-8"))
    for fname, (voice, rate, pitch, speak, note) in TARGETS.items():
        final = os.path.join(AUDIO_DIR, fname)
        raw = os.path.join(TMP_DIR, fname + ".raw.mp3")
        wav = os.path.join(TMP_DIR, fname + ".wav")
        ok, err = await tts(speak, voice, rate, pitch, raw)
        if not ok:
            print(f"FAIL {fname} TTS: {err}", flush=True)
            results[fname] = {"ok": False, "error": err}
            continue
        if not trim_part_to_wav(raw, wav) or not assemble1(wav, final):
            print(f"FAIL {fname} ffmpeg", flush=True)
            results[fname] = {"ok": False, "error": "ffmpeg failed"}
            continue
        dur = ffprobe_duration(final)
        entry = dict(manifest.get(fname, {}))
        entry.update({"ok": True, "engine": "edge-tts", "voice": voice,
                      "rate": rate, "pitch": pitch, "volume": "+0%",
                      "speak": speak, "duration": round(dur, 2),
                      "size": os.path.getsize(final), "note": note})
        manifest[fname] = entry
        results[fname] = dict(entry)
        print(f"OK   {fname}  {dur:.2f}s  {voice} {rate} '{speak}'", flush=True)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    with open(PROGRESS13, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    ok = sum(1 for v in results.values() if v.get("ok"))
    print(f"DONE: {ok}/{len(TARGETS)} regenerated", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
