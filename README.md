# What Held the House (ቤታችንን ያቆመው)

A 60–90 second family film about a childhood in Mihur Gedam, Ethiopia, narrated in Amharic with
English subtitles, and the small code studio that makes it. One file, `storyboard.json`, is the
contract. Five stages read it and write their outputs. Change one shot and only that shot is
regenerated.

## Run it

Requirements: Python 3.10+, FFmpeg 5+ (with libass), `make`.

```bash
git clone <this repo> && cd heritage-short
make setup
cp .env.example .env        # add your Gemini and Cloudflare keys
make film
```

The film is written to `outputs/final/film_16x9.mp4` and `outputs/final/film_9x16.mp4`.

The generated media is committed in `outputs/`, so from a clean clone `make film` finds every
input in the cache, makes no paid or quota-limited calls, and re-renders the edit. To see the
pipeline run with no keys and no committed media, use placeholders:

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

## Regenerate one shot

Edit one `keyframe.prompt` or one `narration.text` in `storyboard.json`, then run `make film`.
`runs.jsonl` shows one new model call for that shot and `cache_hit` for everything else.

## Stages

| Stage | Script | Model | Where it runs |
|---|---|---|---|
| Narration | `pipeline/narration.py` | Gemini Flash TTS (Amharic) | Gemini API |
| Keyframes | `pipeline/keyframes.py` | FLUX.1 schnell (FLUX.2 klein optional) | Cloudflare Workers AI |
| Moving shots | `pipeline/shots.py` | Wan 2.2 TI2V-5B where a clip exists, else FFmpeg Ken Burns | Kaggle / local |
| Music | `pipeline/music.py` | ACE-Step 1.5 | Kaggle |
| Assembly | `pipeline/assemble.py` | FFmpeg: ducking, subtitles, loudness, end card, 16:9 and 9:16 | Local |

The two Kaggle stages cannot be called from a laptop. `kaggle/README.md` explains the hand-off.

## What it costs

Everything ran on free tiers. Measured latency, GPU minutes and list-price equivalents are in
[COSTS.md](COSTS.md).

## Documents

[DESIGN.md](DESIGN.md) · [ARCHITECTURE.md](ARCHITECTURE.md) · [EXPERIMENTS.md](EXPERIMENTS.md) ·
[FAILURES.md](FAILURES.md) · [COSTS.md](COSTS.md) · [ETHICS.md](ETHICS.md)

Made with AI. See ETHICS.md for consent, licences and labelling.
