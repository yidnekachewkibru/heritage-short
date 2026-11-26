"""Shared helpers: storyboard loading and validation, hashing, caching, retries, logging."""
import datetime
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
RUNS = ROOT / "runs.jsonl"
STORYBOARD = ROOT / "storyboard.json"
SCHEMA = ROOT / "schema" / "storyboard.schema.json"

# List-price equivalents in USD, used only for COSTS.md. Edit them when prices change.
PRICES = {
    "gemini_tts_per_1k_chars": 0.015,
    "cloudflare_image_per_image": 0.0011,
    "gpu_t4_per_hour": 0.35,
}


def load_env():
    """Read KEY=VALUE lines from .env into os.environ (without overriding real env vars)."""
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()
MOCK = os.environ.get("HERITAGE_MOCK") == "1"

try:
    # Trust the operating system's certificate store (needed behind company HTTPS inspection).
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass


class StoryboardError(Exception):
    pass


def load_storyboard():
    """Load storyboard.json and validate it against the schema plus semantic rules."""
    import jsonschema

    sb = json.loads(STORYBOARD.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(sb), key=lambda e: list(e.path))
    problems = ["/".join(str(p) for p in e.path) + ": " + e.message for e in errors]
    if not problems:
        ids = [s["id"] for s in sb["shots"]]
        if len(ids) != len(set(ids)):
            problems.append("shots: ids are not unique")
        cues = {c["id"] for c in sb["music_cues"]}
        for s in sb["shots"]:
            if s["music_cue"] not in cues:
                problems.append(f"{s['id']}: unknown music_cue {s['music_cue']}")
            for c in s["characters"]:
                if c not in sb["characters"]:
                    problems.append(f"{s['id']}: unknown character {c}")
                if "{" + c + "}" not in s["keyframe"]["prompt"]:
                    problems.append(f"{s['id']}: character {c} is listed but {{{c}}} is not in the keyframe prompt")
    if problems:
        raise StoryboardError("storyboard.json is invalid:\n  - " + "\n  - ".join(problems))
    return sb


def sha(*parts):
    """Stable short hash of any JSON-serialisable inputs. This is the cache key."""
    blob = json.dumps(parts, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:12]


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def log_call(stage, shot_id, provider, model, params, status, latency_s=0.0, output=None,
             input_hash=None, seed=None, attempt=1, error=None, cost_usd=0.0, gpu_s=None, extra=None):
    """Append one JSON line to runs.jsonl. Called for every model call, cache hit and fallback."""
    rec = {
        "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "stage": stage, "shot_id": shot_id, "provider": provider, "model": model,
        "params": params, "seed": seed, "input_hash": input_hash, "status": status,
        "attempt": attempt, "latency_s": round(latency_s, 3),
        "cost_usd_list_equiv": round(cost_usd, 5), "gpu_s": gpu_s,
        "output": str(Path(output).relative_to(ROOT)) if output else None,
    }
    if error:
        rec["error"] = str(error)[:400]
    if extra:
        rec.update(extra)
    with RUNS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


class RetryableError(Exception):
    pass


def with_retry(fn, on_error, attempts=3, delays=(2, 8, 30)):
    """Call fn(attempt). Retry RetryableError with backoff; on_error(attempt, exc) logs each failure."""
    last = None
    for attempt in range(1, attempts + 1):
        try:
            return fn(attempt)
        except RetryableError as e:
            last = e
            on_error(attempt, e)
            if attempt < attempts:
                time.sleep(delays[min(attempt - 1, len(delays) - 1)])
    raise last


def http_post(url, headers, json_body=None, files=None, data=None, timeout=180):
    """POST and raise RetryableError on 429/5xx/network errors, RuntimeError on other 4xx."""
    import requests

    try:
        r = requests.post(url, headers=headers, json=json_body, files=files, data=data, timeout=timeout)
    except requests.RequestException as e:
        raise RetryableError(f"network: {e}")
    if r.status_code == 429 or r.status_code >= 500:
        raise RetryableError(f"HTTP {r.status_code}: {r.text[:300]}")
    if r.status_code >= 400:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:500]}")
    return r


_last_call = {}


def pace(provider, default_s):
    """Keep at least N seconds between calls to one provider (free tiers allow few calls per minute).
    Override with e.g. TTS_MIN_INTERVAL_S=0 in .env."""
    gap = float(os.environ.get(f"{provider.upper()}_MIN_INTERVAL_S", default_s))
    wait = _last_call.get(provider, 0) + gap - time.time()
    if wait > 0:
        print(f"  waiting {wait:.0f}s ({provider} free tier: max one call every {gap:.0f}s)")
        time.sleep(wait)
    _last_call[provider] = time.time()


def need_env(*names):
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        sys.exit(f"Missing {', '.join(missing)}. Copy .env.example to .env and fill it in, "
                 f"or run with HERITAGE_MOCK=1 to use placeholder media.")
    return [os.environ[n] for n in names]


def run(cmd, cwd=None):
    """Run a command (ffmpeg/ffprobe); raise with stderr tail if it fails."""
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(str(c) for c in cmd[:6])} ...\n{p.stderr[-1500:]}")
    return p


def duration(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(p.stdout.strip())


def read_manifest(stage):
    f = OUT / stage / "manifest.json"
    if not f.exists():
        sys.exit(f"outputs/{stage}/manifest.json not found. Run the {stage} stage first.")
    return json.loads(f.read_text(encoding="utf-8"))


def write_manifest(stage, data):
    d = OUT / stage
    d.mkdir(parents=True, exist_ok=True)
    (d / "manifest.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def only_shots(sb):
    """Honour SHOT=s03 to process a single shot."""
    want = os.environ.get("SHOT")
    return [s for s in sb["shots"] if not want or s["id"] == want]
