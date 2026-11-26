"""Stage: keyframes. A character reference sheet first, then one still per shot.

Consistency comes from three things attached to every prompt: the style block, the fixed character
descriptions, and (for FLUX.2 models, which accept reference images) the approved reference image.
"""
import base64
import os
import time

from common import (MOCK, OUT, PRICES, ROOT, RetryableError, http_post, load_storyboard, log_call, need_env,
                    only_shots, run, sha, with_retry, write_manifest, read_manifest)

STAGE = "keyframes"
SEED_OK = {}  # model -> whether the provider accepts a seed (learned on first call)
CREDS = None


def cf_image(model, prompt, seed, cfg, account, token, ref=None):
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"
    headers = {"Authorization": f"Bearer {token}"}
    if "flux-2" in model:
        # FLUX.2 on Workers AI takes multipart form data and optional reference images.
        files = {"prompt": (None, prompt), "seed": (None, str(seed)),
                 "width": (None, str(cfg["width"])), "height": (None, str(cfg["height"]))}
        if ref:
            files["input_image_0"] = ("ref.jpg", open(ref, "rb"), "image/jpeg")
        r = http_post(url, headers, files=files)
    else:
        body = {"prompt": prompt, "steps": cfg.get("steps", 4)}
        if SEED_OK.get(model, True):
            body["seed"] = seed
        try:
            r = http_post(url, headers, json_body=body)
        except RuntimeError as e:
            # Some Workers AI models (e.g. FLUX.1 schnell) reject a seed. Resend without it and
            # remember, so the log says the seed was not honoured for this model.
            if "seed" in body and "/seed" in str(e):
                SEED_OK[model] = False
                body.pop("seed")
                r = http_post(url, headers, json_body=body)
            else:
                raise
    if r.headers.get("content-type", "").startswith("image/"):
        return r.content
    try:
        return base64.b64decode(r.json()["result"]["image"])
    except (KeyError, TypeError, ValueError):
        raise RetryableError(f"no image in response: {r.text[:300]}")


def make(kind, name, prompt, seed, cfg, model, creds, out_dir, ref=None):
    global CREDS
    h = sha(kind, model, prompt, seed, cfg.get("steps"), cfg["width"], cfg["height"], bool(ref))
    out = out_dir / f"{name}_{h}.jpg"
    params = {"prompt": prompt, "steps": cfg.get("steps"), "w": cfg["width"], "h": cfg["height"],
              "ref": os.path.basename(ref) if ref else None}
    if out.exists():
        log_call(STAGE, name, "cache", model, params, "cache_hit", output=out, input_hash=h, seed=seed)
        print(f"{name}: cached")
    elif MOCK:
        colour = "0x" + sha(name)[:6]
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={colour}:s=1024x1024:d=1",
             "-vf", f"drawtext=fontfile=assets/fonts/DejaVuSans.ttf:text='{name}':fontsize=160:"
                    f"fontcolor=white:x=(w-tw)/2:y=(h-th)/2",
             "-frames:v", "1", out], cwd=ROOT)
        log_call(STAGE, name, "mock", "mock", params, "ok", output=out, input_hash=h, seed=seed)
        print(f"{name}: mock image")
    else:
        CREDS = CREDS or tuple(need_env("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN"))

        def attempt(n):
            t0 = time.time()
            out.write_bytes(cf_image(model, prompt, seed, cfg, *CREDS, ref=ref))
            log_call(STAGE, name, "cloudflare", model, params, "ok", latency_s=time.time() - t0, output=out,
                     input_hash=h, seed=seed, attempt=n, cost_usd=PRICES["cloudflare_image_per_image"],
                     extra={"seed_honoured": SEED_OK.get(model, True)})

        with_retry(attempt, lambda n, e: log_call(STAGE, name, "cloudflare", model, params, "error",
                                                  input_hash=h, seed=seed, attempt=n, error=e))
        print(f"{name}: generated")
    return out, h


def main():
    sb = load_storyboard()
    cfg = sb["image"]
    model = "mock" if MOCK else os.environ.get("CF_IMAGE_MODEL", cfg["model"])
    creds = None  # asked for only when an image is not cached
    refs_dir, kf_dir = OUT / "refs", OUT / STAGE
    refs_dir.mkdir(parents=True, exist_ok=True)
    kf_dir.mkdir(parents=True, exist_ok=True)

    # 1. Reference sheet: one approved portrait per character, generated before any shot.
    refs = {}
    for i, (name, desc) in enumerate(sb["characters"].items()):
        prompt = f"Character reference portrait, full body, neutral pose, plain cream background: {desc}. {sb['style_block']}"
        refs[name], _ = make("ref", f"ref_{name}", prompt, 500 + i, cfg, model, creds, refs_dir)

    # 2. One keyframe per shot, with the same character text and style block every time.
    manifest = read_manifest(STAGE) if (kf_dir / "manifest.json").exists() else {}
    for s in only_shots(sb):
        prompt = s["keyframe"]["prompt"]
        for name, desc in sb["characters"].items():
            prompt = prompt.replace("{" + name + "}", desc)
        prompt = f"{prompt}. {s['shot_size'].replace('_', ' ')} shot. {sb['style_block']}"
        ref = str(refs[s["characters"][0]]) if s["characters"] and "flux-2" in model else None
        out, h = make("keyframe", s["id"], prompt, s["keyframe"]["seed"], cfg, model, creds, kf_dir, ref=ref)
        manifest[s["id"]] = {"file": str(out.relative_to(OUT.parent)), "hash": h}
    write_manifest(STAGE, manifest)


if __name__ == "__main__":
    main()
