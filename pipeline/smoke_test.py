"""Call each hosted provider once and log latency, so you know early what works."""
import time

from common import http_post, log_call, need_env

gem, acct, tok = need_env("GEMINI_API_KEY", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN")
tests = {
    "gemini-text": lambda: http_post(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",
        {"x-goog-api-key": gem}, json_body={"contents": [{"parts": [{"text": "Say hello in Amharic."}]}]}),
    "cloudflare-image": lambda: http_post(
        f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell",
        {"Authorization": f"Bearer {tok}"}, json_body={"prompt": "a thatched house on a green hill, gouache", "steps": 4}),
}
for name, fn in tests.items():
    t0 = time.time()
    try:
        fn()
        log_call("smoke", name, name.split("-")[0], name, {}, "ok", latency_s=time.time() - t0)
        print(f"{name}: ok in {time.time() - t0:.1f}s")
    except Exception as e:  # noqa: BLE001 - a smoke test reports every failure
        log_call("smoke", name, name.split("-")[0], name, {}, "error", latency_s=time.time() - t0, error=e)
        print(f"{name}: FAILED {str(e)[:200]}")
print("TTS is tested by: make narration SHOT=s01")
