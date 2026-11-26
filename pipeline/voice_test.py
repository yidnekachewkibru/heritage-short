"""Experiment helper: say one shot's line with several voices, side by side.

  python pipeline/voice_test.py Algieba Charon Umbriel           (uses s01)
  $env:SHOT="s07"; python pipeline/voice_test.py Algieba Charon   (another line)

Writes outputs/experiments/<shot>_<voice>_<hash>.wav and logs each call to runs.jsonl
(stage "experiment"). Does not change storyboard.json: copy the winner into voice.voice_name.
"""
import os
import sys
import time
import wave

from common import (MOCK, OUT, RetryableError, duration, load_storyboard, log_call, need_env, run, sha,
                    with_retry)
from narration import loudness, synth

voices = sys.argv[1:] or ["Algieba", "Charon", "Umbriel"]
sb = load_storyboard()
shot = next(s for s in sb["shots"] if s["id"] == os.environ.get("SHOT", "s01"))
text = shot["narration"]["text"]
d = OUT / "experiments"
d.mkdir(parents=True, exist_ok=True)
key = None if MOCK else need_env("GEMINI_API_KEY")[0]
print(f"{shot['id']}: {len(text.split())} words")
for v in voices:
    voice = {**sb["voice"], "voice_name": v}
    model = os.environ.get("GEMINI_TTS_MODEL", voice["model"])
    h = sha("voice_test", model, v, voice.get("style_instruction", ""), text)
    out = d / f"{shot['id']}_{v}_{h}.wav"
    params = {"voice": v, "chars": len(text)}
    if not out.exists():
        if MOCK:
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=200:duration=6", "-ar", "24000", out])
        else:
            def attempt(n):
                t0 = time.time()
                pcm, rate, used = synth(text, voice, key)
                with wave.open(str(out), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(rate)
                    w.writeframes(pcm)
                log_call("experiment", shot["id"], "gemini", used, params, "ok", latency_s=time.time() - t0,
                         output=out, input_hash=h, attempt=n)

            with_retry(attempt, lambda n, e: log_call("experiment", shot["id"], "gemini", model, params, "error",
                                                      input_hash=h, attempt=n, error=e))
    secs = duration(out)
    print(f"  {v:<14} {secs:5.1f}s  {loudness(out):6.1f} LUFS  {len(text.split()) / secs:.2f} words/s  -> {out.relative_to(OUT.parent)}")
