"""Stage: moving shots. Uses a Wan 2.2 clip when one exists for the shot, else a Ken Burns move.

Wan 2.2 runs on Kaggle, which a laptop cannot call. So this stage writes kaggle/jobs.json listing
the shots that still need a clip. The notebook writes outputs/shots/wan/<shot>_<hash>.mp4; when
that file is present this stage uses it. Any shot without a clip falls back to FFmpeg zoompan, so
the film always completes.
"""
import json
import time

from common import (OUT, ROOT, duration, file_sha, load_storyboard, log_call, only_shots, read_manifest,
                    run, sha, write_manifest)

STAGE = "shots"
SIZE = 1080


def shot_duration(shot, narr, sb):
    return round(max(shot.get("min_duration_s", 6.0), narr["duration_s"] + 0.3 + sb["voice"].get("pause_after_s", 0.6)), 3)


def ken_burns(img, move, secs, fps, out):
    n = int(round(secs * fps))
    cx, cy = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    z, x, y = {
        "zoom_in": (f"1+0.12*on/{n}", cx, cy),
        "zoom_out": (f"1.12-0.12*on/{n}", cx, cy),
        "pan_right": ("1.12", f"(iw-iw/zoom)*on/{n}", cy),
        "pan_left": ("1.12", f"(iw-iw/zoom)*(1-on/{n})", cy),
    }[move]
    vf = (f"scale=1620:1620:force_original_aspect_ratio=increase,crop=1620:1620,"
          f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={SIZE}x{SIZE}:fps={fps},format=yuv420p")
    run(["ffmpeg", "-y", "-i", ROOT / img, "-vf", vf, "-frames:v", n, "-c:v", "libx264", "-crf", "18",
         "-preset", "veryfast", "-r", fps, out])


def conform_clip(src, secs, fps, out):
    """Trim the weak first 0.3 s of a generated clip, hold the last frame if it is too short."""
    vf = (f"trim=start=0.3,setpts=PTS-STARTPTS,scale={SIZE}:{SIZE}:force_original_aspect_ratio=increase,"
          f"crop={SIZE}:{SIZE},fps={fps},tpad=stop_mode=clone:stop_duration={secs},format=yuv420p")
    run(["ffmpeg", "-y", "-i", src, "-vf", vf, "-t", secs, "-an", "-c:v", "libx264", "-crf", "18",
         "-preset", "veryfast", out])


def main():
    sb = load_storyboard()
    narr, keys = read_manifest("narration"), read_manifest("keyframes")
    fps = sb["export"]["fps"]
    d, wan = OUT / STAGE, OUT / STAGE / "wan"
    wan.mkdir(parents=True, exist_ok=True)
    manifest = read_manifest(STAGE) if (d / "manifest.json").exists() else {}
    jobs = []
    for s in only_shots(sb):
        sid, secs = s["id"], shot_duration(s, narr[s["id"]], sb)
        kh = keys[sid]["hash"]
        wan_hash = sha("wan", kh, s["motion"]["prompt"], sb["video"])
        clip = wan / f"{sid}_{wan_hash}.mp4"
        if clip.exists():
            h = sha(STAGE, "wan", file_sha(clip), secs, fps)
            out, source = d / f"{sid}_{h}.mp4", "wan"
        else:
            if s["motion"].get("use_video_model"):
                jobs.append({"shot_id": sid, "keyframe": keys[sid]["file"], "prompt": s["motion"]["prompt"],
                             "output": f"{sid}_{wan_hash}.mp4", **sb["video"]})
            h = sha(STAGE, "kenburns", kh, s["motion"]["fallback"], secs, fps)
            out, source = d / f"{sid}_{h}.mp4", "kenburns"
        params = {"source": source, "seconds": secs, "fps": fps, "move": s["motion"]["fallback"]}
        if out.exists():
            log_call(STAGE, sid, "cache", source, params, "cache_hit", output=out, input_hash=h)
            print(f"{sid}: cached ({source})")
        else:
            t0 = time.time()
            if source == "wan":
                conform_clip(clip, secs, fps, out)
            else:
                ken_burns(keys[sid]["file"], s["motion"]["fallback"], secs, fps, out)
            status = "ok" if source == "wan" or not s["motion"].get("use_video_model") else "fallback"
            log_call(STAGE, sid, "ffmpeg", source, params, status, latency_s=time.time() - t0, output=out, input_hash=h)
            print(f"{sid}: rendered ({source}, {secs}s)")
        manifest[sid] = {"file": str(out.relative_to(ROOT)), "hash": h, "duration_s": round(duration(out), 3), "source": source}
    write_manifest(STAGE, manifest)
    (ROOT / "kaggle" / "jobs.json").write_text(json.dumps(jobs, indent=2), encoding="utf-8")
    print(f"{len(jobs)} shot(s) waiting for a Wan 2.2 clip: see kaggle/jobs.json")


if __name__ == "__main__":
    main()
