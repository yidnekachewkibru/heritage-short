"""Stage: music. Uses the ACE-Step candidate named in storyboard.json (music_cues[].chosen_file).

ACE-Step 1.5 runs on Kaggle (see kaggle/README.md). Put the candidates in outputs/music/candidates/,
listen, and set chosen_file. Until a file is chosen this stage writes a quiet synthesised pad as a
temp track so the radio cut and the edit can be tested; that fallback is logged as such.
"""
import json
import time

from common import OUT, ROOT, duration, file_sha, load_storyboard, log_call, run, sha, write_manifest

STAGE = "music"


def temp_pad(secs, out):
    """A minor pad (A2, E3, A3, C4) with slow tremolo. A placeholder, not the final score."""
    tones = [110.0, 164.81, 220.0, 261.63]
    cmd = ["ffmpeg", "-y"]
    for f in tones:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency={f}:duration={secs}"]
    cmd += ["-filter_complex",
            f"amix=inputs={len(tones)}:normalize=1,tremolo=f=0.25:d=0.5,lowpass=f=1200,"
            f"afade=t=in:d=3,afade=t=out:st={max(secs - 4, 0)}:d=4,volume=0.6",
            "-ar", "48000", "-ac", "2", out]
    run(cmd)


def main():
    sb = load_storyboard()
    d = OUT / STAGE
    (d / "candidates").mkdir(parents=True, exist_ok=True)
    cue = sb["music_cues"][0]
    chosen = cue.get("chosen_file") or ""
    params = {k: cue.get(k) for k in ("caption", "bpm", "key", "duration_s", "instrumental")}
    if chosen and (ROOT / chosen).exists():
        src = ROOT / chosen
        h = file_sha(src)
        log_call(STAGE, cue["id"], "kaggle", "ACE-Step-1.5", params, "cache_hit", output=src, input_hash=h, seed=cue.get("seed"))
        info = {"file": chosen, "hash": h, "source": "ace-step", "duration_s": round(duration(src), 2)}
        print(f"score: {chosen}")
    else:
        if chosen:
            print(f"warning: chosen_file {chosen} not found; using the temp pad")
        h = sha(STAGE, "temp_pad", cue["duration_s"])
        out = d / f"temp_pad_{h}.wav"
        if out.exists():
            log_call(STAGE, cue["id"], "cache", "ffmpeg-temp-pad", params, "cache_hit", output=out, input_hash=h)
        else:
            t0 = time.time()
            temp_pad(cue["duration_s"] + 10, out)
            log_call(STAGE, cue["id"], "ffmpeg", "ffmpeg-temp-pad", params, "fallback", latency_s=time.time() - t0,
                     output=out, input_hash=h)
        info = {"file": str(out.relative_to(ROOT)), "hash": h, "source": "temp_pad", "duration_s": round(duration(out), 2)}
        print("score: temp pad (placeholder). Generate ACE-Step candidates and set chosen_file.")
    write_manifest(STAGE, info)
    (ROOT / "kaggle" / "music_job.json").write_text(json.dumps(cue, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
