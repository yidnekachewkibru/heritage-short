"""Kaggle notebook cell: Wan 2.2 TI2V-5B image-to-video for the shots in jobs.json.

UNTESTED on a T4 by the repo author: check the model card for the current pipeline class and
memory settings (https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers). Draft at 480p.
    pip install -U diffusers transformers accelerate ftfy imageio imageio-ffmpeg
"""
import datetime
import json
import time
from pathlib import Path

import torch
from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
from diffusers.utils import export_to_video, load_image

INPUT = Path("/kaggle/input/heritage-jobs")      # the dataset you uploaded
OUT = Path("/kaggle/working/wan")
OUT.mkdir(parents=True, exist_ok=True)
MODEL = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"

vae = AutoencoderKLWan.from_pretrained(MODEL, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(MODEL, vae=vae, torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()   # needed to fit 16 GB; slower

for job in json.loads((INPUT / "jobs.json").read_text()):
    out = OUT / job["output"]
    if out.exists():
        continue                   # resume after a session timeout
    image = load_image(str(INPUT / Path(job["keyframe"]).name)).resize((480, 480))
    frames = job["seconds"] * job["fps"] + 1
    t0 = time.time()
    video = pipe(image=image, prompt=job["prompt"], height=480, width=480, num_frames=frames,
                 num_inference_steps=30, guidance_scale=5.0,
                 generator=torch.Generator("cuda").manual_seed(0)).frames[0]
    export_to_video(video, str(out), fps=job["fps"])
    secs = round(time.time() - t0, 1)
    rec = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "stage": "shots", "shot_id": job["shot_id"], "provider": "kaggle", "model": MODEL,
           "params": {"prompt": job["prompt"], "resolution": "480p", "frames": frames, "steps": 30},
           "seed": 0, "input_hash": job["output"].split("_")[1].split(".")[0], "status": "ok", "attempt": 1,
           "latency_s": secs, "cost_usd_list_equiv": 0.0, "gpu_s": secs, "output": f"outputs/shots/wan/{job['output']}"}
    with open("/kaggle/working/wan_runs.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(job["shot_id"], secs, "s")
