# GPU jobs on Kaggle (Wan 2.2 and ACE-Step 1.5)

Kaggle cannot be called from a laptop, so the pipeline hands work to it through two small JSON
files and picks the results up from fixed folders. Nothing here needs an API key.

## Music: ACE-Step 1.5 (needed for the original score)

1. Run `make music` locally. It writes `kaggle/music_job.json` (caption, bpm, key, duration, seed).
2. New Kaggle notebook, GPU T4 x2, internet on. Install ACE-Step 1.5 by following the README at
   https://github.com/ACE-Step/ACE-Step-1.5 (the install and inference commands change between
   releases, so copy them from there, not from memory).
3. Generate **3 candidates** (seeds 7, 8, 9) with the values in `music_job.json`:
   instrumental, 90 seconds, bpm and key in the metadata fields, not in the caption.
4. Note the seconds each one took. Download them to `outputs/music/candidates/` as
   `c1_seed7.wav`, `c1_seed8.wav`, `c1_seed9.wav`.
5. Listen to each quietly under the narration, pick one, write why in EXPERIMENTS.md, and set
   `music_cues[0].chosen_file` in `storyboard.json`, e.g. `outputs/music/candidates/c1_seed8.wav`.
6. Add one line per candidate to `runs.jsonl` (copy the format of an existing line: stage `music`,
   provider `kaggle`, model `ACE-Step-1.5`, seed, `latency_s`, `gpu_s`).

Until a file is chosen, `make film` uses a synthesised temp pad and logs it as a fallback.

## Moving shots: Wan 2.2 TI2V-5B (optional; Ken Burns is the fallback)

1. Run `make shots` locally. It writes `kaggle/jobs.json`: one entry per shot that has
   `"use_video_model": true` and no clip yet, with the keyframe path, the motion prompt and the
   exact output filename (the filename contains the cache hash).
2. Upload `kaggle/jobs.json` and the listed keyframes from `outputs/keyframes/` as a Kaggle dataset.
3. Run `kaggle/wan_i2v.py` in a GPU notebook. It saves each clip as soon as it is done and writes
   `wan_runs.jsonl` with the seconds each clip took.
4. Download the clips to `outputs/shots/wan/` and append `wan_runs.jsonl` to `runs.jsonl`.
5. Run `make film`. Only the shots that received a clip are re-rendered.

`wan_i2v.py` was written from the model card and has not been run by the author of this repo on a
T4. Expect to adjust it; record what you changed in FAILURES.md.
