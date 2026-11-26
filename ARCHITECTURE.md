# Architecture

## The contract

`storyboard.json` holds everything that decides what the film is: the style block, the character
descriptions, and for each shot its reason, keyframe prompt and seed, motion prompt and fallback
move, narration line and English subtitle, and music cue. Prompts and seeds live here, not in
code, so a run can be reproduced and explained.

`schema/storyboard.schema.json` is validated at the start of every stage (`common.load_storyboard`).
Beyond the schema, the loader checks that shot ids are unique, every music cue exists, and every
listed character is known and actually appears in the keyframe prompt. An invalid storyboard stops
the run before any model is called.

## Stages

```
storyboard.json
   ├─ narration.py  → outputs/narration/<shot>_<hash>.wav   + manifest.json (durations)
   ├─ keyframes.py  → outputs/refs/ref_<char>_<hash>.jpg, outputs/keyframes/<shot>_<hash>.jpg + manifest.json
   ├─ shots.py      → outputs/shots/<shot>_<hash>.mp4       + manifest.json, kaggle/jobs.json
   ├─ music.py      → outputs/music/…                       + manifest.json, kaggle/music_job.json
   └─ assemble.py   → outputs/final/radio_cut.mp4 | film_16x9.mp4, film_9x16.mp4
```

Each stage reads the storyboard and the manifests of the stages before it, and writes its own
manifest. A stage never reads another stage's internals, only its manifest.

**Timing comes from the voice.** A shot lasts `max(min_duration_s, narration length + 0.3 s lead +
pause_after_s)`. The shots stage and the assembly stage use the same rule, so picture and sound
stay in step when a narration line changes.

## Caching

Every generated file is named `<shot>_<hash>.<ext>`, where the hash is the SHA-256 of that call's
inputs:

| Stage | Hash inputs |
|---|---|
| Narration | model, voice name, style instruction, narration text |
| Reference image | model, prompt (character text + style block), seed, steps, size |
| Keyframe | model, full prompt (shot prompt + character text + style block), seed, steps, size, reference used |
| Shot (Ken Burns) | keyframe hash, move, duration, fps |
| Shot (Wan clip) | keyframe hash, motion prompt, video settings → the filename Kaggle must write |
| Music | the bytes of the chosen file |

If the file exists the call is skipped and logged as `cache_hit`. Changing one narration line
changes one narration hash, and that shot's duration, so that shot's clip is re-rendered; nothing
else is. Changing the style block changes every keyframe hash, on purpose.

Assembly is not cached: it is deterministic FFmpeg and takes about a minute.

## Failure handling

- **Retries.** Hosted calls go through `common.with_retry`: three attempts with 2 s, 8 s and 30 s
  backoff on HTTP 429, 5xx and network errors. Other 4xx errors fail at once, since retrying a bad
  request does not help. Every failed attempt is logged with `status: error`.
- **Fallbacks.** A shot without a Wan clip is rendered as a Ken Burns move (`status: fallback` when
  a clip was wanted). With no chosen score, a synthesised temp pad is used and logged as a fallback.
- **Kaggle hand-off.** Kaggle cannot be driven from a laptop. `shots.py` writes `kaggle/jobs.json`
  with the exact output filename for each wanted clip; the notebook saves each clip as it finishes,
  so a session timeout loses at most one clip.
- **Length gate.** `assemble.py film` exits with an error if the film is outside 60–90 s.

## Logging

`runs.jsonl` gets one line per model call, cache hit, fallback and assembly: timestamp, stage,
shot, provider, model, parameters, seed, input hash, status, attempt, latency, list-price cost,
GPU seconds and output path. `make costs` turns it into the table in COSTS.md.

## Secrets

Keys are read from `.env`, which is git-ignored. `.env.example` lists the names only.

## Picture format

Keyframes are square with the subject centred. Shots are rendered as a 1080×1080 master. Each
export places the square over a blurred fill of itself: centred for 16:9, raised for 9:16 so the
subtitles sit under the picture and above the area covered by platform buttons.
