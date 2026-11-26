# What Held the House (ቤታችንን ያቆመው)

A 60–90 second family film about a childhood in Mihur Gedam, Ethiopia, narrated in Amharic with
English subtitles, and the small code studio that makes it. One file, `storyboard.json`, is the
contract. Five stages read it and write their outputs. Change one shot and only that shot is
regenerated.

## Run it

Requirements: Python 3.10+, FFmpeg 5+ (with libass), `make`.

```bash
git clone https://github.com/yidnekachewkibru/heritage-short && cd heritage-short
python -m pip install -r requirements.txt
python pipeline/film.py
```

`python pipeline/film.py` is the one command: it runs every stage in order on Windows, macOS or
Linux (`make film` does the same where `make` is installed). The generated media is committed in
`outputs/`, so from a clean clone every stage finds its inputs in the cache and **no API key is
needed** to re-render the film. Keys (`cp .env.example .env`) are only needed when you change a
prompt or a narration line.

The film is written to `outputs/final/film_16x9.mp4` and `outputs/final/film_9x16.mp4`.

To see the pipeline run end to end with placeholder media and no keys:

```bash
make mock
```

## Other commands

| Command | What it does |
|---|---|
| `make validate` | Check `storyboard.json` against `schema/storyboard.schema.json` |
| `make smoke` | Call each provider once and log latency to `runs.jsonl` |
| `make radio` | Narration over music on a black screen (`outputs/final/radio_cut.mp4`), for the first user test |
| `make narration` / `keyframes` / `shots` / `music` | Run one stage |
| `make narration SHOT=s03` | Run a stage for one shot |
| `make costs` | Table of calls, latency and list-price cost from `runs.jsonl` |
| `python pipeline/sb_set.py "shots.s03.keyframe.prompt=…"` | Change storyboard values from the command line; validated before saving |
| `python pipeline/voice_test.py Algieba Charon` | Say one line with several voices for comparison |

## Limits of this version

- The score is a synthesised pad, not an ACE-Step composition (no time left for Kaggle).
- The mother is not consistent across shots (FAILURES 11) and a short glitch remains at the end of
  each narration line (FAILURES 9).

## Regenerate one shot

Edit one `keyframe.prompt` or one `narration.text` in `storyboard.json`, then run `make film`.
`runs.jsonl` shows one new model call for that shot and `cache_hit` for everything else.

## Stages

| Stage | Script | Model | Where it runs |
|---|---|---|---|
| Narration | `pipeline/narration.py` | Gemini Flash TTS (Amharic) | Gemini API |
| Keyframes | `pipeline/keyframes.py` | FLUX.1 schnell (FLUX.2 klein optional) | Cloudflare Workers AI |
| Moving shots | `pipeline/shots.py` | FFmpeg Ken Burns moves for this version; Wan 2.2 TI2V-5B used when a clip is supplied | Local / Kaggle |
| Music | `pipeline/music.py` | Synthesised A-minor pad in FFmpeg for this version; ACE-Step 1.5 hand-off ready (`kaggle/README.md`) | Local / Kaggle |
| Assembly | `pipeline/assemble.py` | FFmpeg: ducking, subtitles, loudness, end card, 16:9 and 9:16 | Local |

The two Kaggle stages cannot be called from a laptop. `kaggle/README.md` explains the hand-off.

## What it costs

Everything ran on free tiers. Measured latency, GPU minutes and list-price equivalents are in
[COSTS.md](COSTS.md).

## Documents

[DESIGN.md](DESIGN.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [EXPERIMENTS.md](EXPERIMENTS.md) ·
[FAILURES.md](FAILURES.md) · [COSTS.md](COSTS.md) · [ETHICS.md](ETHICS.md)

Made with AI. See ETHICS.md for consent, licences and labelling.
