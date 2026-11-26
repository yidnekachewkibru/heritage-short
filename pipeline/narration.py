"""Stage: narration. One WAV per shot from Gemini TTS, cached by a hash of its inputs."""
import base64
import os
import time
import wave

from common import (MOCK, OUT, PRICES, RetryableError, duration, http_post, load_storyboard, log_call,
                    need_env, only_shots, read_manifest, run, sha, with_retry, write_manifest)

STAGE = "narration"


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
    key = None if MOCK else need_env("GEMINI_API_KEY")[0]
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
        manifest[s["id"]] = {"file": str(out.relative_to(OUT.parent)), "hash": h, "duration_s": round(duration(out), 3)}
    write_manifest(STAGE, manifest)
    total = sum(m["duration_s"] for m in manifest.values())
    print(f"narration total: {total:.1f}s across {len(manifest)} shots")


if __name__ == "__main__":
    main()
