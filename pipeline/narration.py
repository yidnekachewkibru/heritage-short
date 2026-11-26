"""Stage: narration. One WAV per shot from Gemini TTS, cached by a hash of its inputs."""
import base64
import os
import time
import wave

from common import (MOCK, OUT, PRICES, RetryableError, duration, http_post, load_storyboard, log_call,
                    need_env, only_shots, pace, read_manifest, run, sha, with_retry, write_manifest)

STAGE = "narration"


def loudness(path):
    """Integrated loudness (LUFS) of one file, used to level every line to the same loudness."""
    import json as _json
    p = run(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    return float(_json.loads(p.stderr[p.stderr.rindex("{"):p.stderr.rindex("}") + 1])["input_i"])


def prompt_text(voice, text):
    """An empty style_instruction sends the narration alone. Gemini TTS read any English
    instruction in front of the Amharic text aloud (see EXPERIMENTS.md), so the default is none."""
    style = voice.get("style_instruction", "").strip().rstrip(" .:")
    return f"{style}: {text}" if style else text


def synth(text, voice, key):
    model = os.environ.get("GEMINI_TTS_MODEL", voice["model"])
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {
        "contents": [{"parts": [{"text": prompt_text(voice, text)}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice["voice_name"]}}},
        },
    }
    pace("tts", 21)  # Gemini TTS free tier: 3 requests per minute, 10 per day
    r = http_post(url, {"x-goog-api-key": key}, json_body=body)
    try:
        part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
    except (KeyError, IndexError, TypeError):
        raise RetryableError(f"no audio in response: {r.text[:300]}")
    rate = 24000
    for bit in part.get("mimeType", "").split(";"):
        if bit.strip().startswith("rate="):
            rate = int(bit.split("=")[1])
    return base64.b64decode(part["data"]), rate, model


def main():
    sb = load_storyboard()
    voice = sb["voice"]
    d = OUT / STAGE
    d.mkdir(parents=True, exist_ok=True)
    try:
        manifest = read_manifest(STAGE) if (d / "manifest.json").exists() else {}
    except SystemExit:
        manifest = {}
    key = None  # asked for only when a line is not cached, so a clean clone with committed outputs needs no key
    for s in only_shots(sb):
        text = s["narration"]["text"]
        model = "mock" if MOCK else os.environ.get("GEMINI_TTS_MODEL", voice["model"])
        h = sha(STAGE, model, voice["voice_name"], voice["style_instruction"], text)
        out = d / f"{s['id']}_{h}.wav"
        params = {"voice": voice["voice_name"], "style": voice["style_instruction"], "chars": len(text)}
        if out.exists():
            log_call(STAGE, s["id"], "cache", model, params, "cache_hit", output=out, input_hash=h)
            print(f"{s['id']}: cached")
        elif MOCK:
            secs = round(len(text.split()) * 0.42, 2)
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"sine=frequency=170:duration={secs}",
                 "-af", "volume=0.25,tremolo=f=4:d=0.8", "-ar", "24000", "-ac", "1", out])
            log_call(STAGE, s["id"], "mock", "mock", params, "ok", output=out, input_hash=h)
            print(f"{s['id']}: mock tone")
        else:
            key = key or need_env("GEMINI_API_KEY")[0]

            def attempt(n):
                t0 = time.time()
                pcm, rate, used = synth(text, voice, key)
                with wave.open(str(out), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(rate)
                    w.writeframes(pcm)
                log_call(STAGE, s["id"], "gemini", used, params, "ok", latency_s=time.time() - t0, output=out,
                         input_hash=h, attempt=n, cost_usd=len(text) / 1000 * PRICES["gemini_tts_per_1k_chars"])

            with_retry(attempt, lambda n, e: log_call(STAGE, s["id"], "gemini", model, params, "error",
                                                      input_hash=h, attempt=n, error=e))
            print(f"{s['id']}: generated")
        secs = round(duration(out), 3)
        manifest[s["id"]] = {"file": str(out.relative_to(OUT.parent)), "hash": h, "duration_s": secs,
                             "lufs": loudness(out), "words_per_s": round(len(text.split()) / secs, 2)}
    write_manifest(STAGE, manifest)
    total = sum(m["duration_s"] for m in manifest.values())
    print(f"narration total: {total:.1f}s across {len(manifest)} shots")
    for sid, m in sorted(manifest.items()):
        print(f"  {sid}: {m['duration_s']:5.1f}s  {m.get('lufs', 0):6.1f} LUFS  {m.get('words_per_s', 0):.2f} words/s")


if __name__ == "__main__":
    main()
