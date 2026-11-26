# What Held the House (ቤታችንን ያቆመው)

A 60–90 second family film about a childhood in Mihur Gedam, Ethiopia, narrated in Amharic with
English subtitles, and the small code studio that makes it. One file, `storyboard.json`, is the
contract between every stage. Five stages read it and write their outputs, and every result is
cached by a hash of its inputs, so changing one shot regenerates only that shot.

**The story:** a grown child shows a father who worked as a trader in the city the quiet mornings in
the village, where the mother's daily work held the home together, and thanks them both. The
audience is that father, watching on his phone.

**Watch:** 9:16 <link> · 16:9 <link> · walkthrough <link>

## Run it (one command)

Requirements: **Python 3.10+** and **FFmpeg 5+** built with libass (the Windows build from
`winget install Gyan.FFmpeg` works). No `make` needed.

```bash
git clone https://github.com/yidnekachewkibru/heritage-short
cd heritage-short
python -m pip install -r requirements.txt
python pipeline/film.py
```

The film is written to `outputs/final/film_9x16.mp4` and `outputs/final/film_16x9.mp4`
(about 2 minutes on a laptop).

The generated media is committed in `outputs/`, so from a clean clone every stage finds its inputs
in the cache and **no API key is needed**; only the FFmpeg edit runs again. On macOS or Linux,
`make film` does the same.

### Keys (only to change a prompt or a narration line)

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

| Variable | Where to get it |
|---|---|
| `GEMINI_API_KEY` | Google AI Studio → Get API key (free tier) |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare dashboard → Workers AI (shown on the page) |
| `CLOUDFLARE_API_TOKEN` | Cloudflare → API Tokens → Create Token → "Workers AI" template |

`.env` is git-ignored; never commit it. Check the setup with `python pipeline/smoke_test.py`.

### Try it without keys or media

```bash
# Windows PowerShell:  $env:HERITAGE_MOCK="1"; python pipeline/film.py
HERITAGE_MOCK=1 python pipeline/film.py
```
Runs the whole pipeline with placeholder images, tones and pads.

## Regenerate one shot

```bash
python pipeline/sb_set.py "shots.s06.keyframe.prompt=Seen from behind, {father} walks away down a red dirt road at dawn"
python pipeline/film.py
```
`sb_set.py` validates the storyboard before saving. `runs.jsonl` then shows new calls only for s06
(its keyframe, its shot and the assembly) and `cache_hit` for everything else. Editing
`storyboard.json` by hand works the same way.

## Commands

| Command | What it does |
|---|---|
| `python pipeline/film.py` | The whole pipeline: validate, narration, keyframes, shots, music, both films |
| `python pipeline/film.py radio` | Narration over music on a black screen (`outputs/final/radio_cut.mp4`), the first user test |
| `python pipeline/validate.py` | Check `storyboard.json` against `schema/storyboard.schema.json` and list each shot's reason |
| `python pipeline/<stage>.py` | Run one stage: `narration`, `keyframes`, `shots`, `music`, `assemble film\|radio` |
| `SHOT=s03 python pipeline/narration.py` | One stage for one shot (PowerShell: `$env:SHOT="s03"; …`) |
| `python pipeline/assemble.py radio voice_only` | Test mixes (`voice_only`, `no_duck`) used to isolate an audio problem |
| `python pipeline/sb_set.py path=value …` | Change storyboard values safely (e.g. `mix.voice_lufs=-16`) |
| `python pipeline/voice_test.py Algieba Charon` | Say one line with several TTS voices and log each call |
| `python pipeline/costs.py` | Calls, cache hits, errors, latency and list-price cost per stage from `runs.jsonl` |
| `python pipeline/smoke_test.py` | Call each provider once and log latency |

## Stages

| Stage | Script | Model / tool | Where it runs |
|---|---|---|---|
| Narration | `pipeline/narration.py` | Gemini 3.8 Flash TTS, Amharic, one file per shot | Gemini API |
| Keyframes | `pipeline/keyframes.py` | Character reference sheet, then FLUX.1 schnell per shot | Cloudflare Workers AI |
| Moving shots | `pipeline/shots.py` | FFmpeg Ken Burns moves; a Wan 2.2 TI2V-5B clip is used when one is supplied | Local (Kaggle for Wan) |
| Music | `pipeline/music.py` | Synthesised A-minor pad (FFmpeg) in this version; ACE-Step 1.5 hand-off ready | Local (Kaggle for ACE-Step) |
| Assembly | `pipeline/assemble.py` | Per-line loudness levelling, room tone, ducking, subtitles, end card, two-pass loudness to -14 LUFS, 16:9 and 9:16 | Local |

Kaggle cannot be called from a laptop; `kaggle/README.md` explains the hand-off by JSON job files.

## Repository layout

```
storyboard.json        the contract: shots, prompts, seeds, reasons, narration, music cue, mix
schema/                JSON Schema, validated before every stage
pipeline/              one script per stage + common.py (cache, retries, logging) + tools
kaggle/                GPU hand-off for Wan 2.2 and ACE-Step
assets/fonts/          DejaVu Sans, so subtitles render on any OS
outputs/               every generated file, named <shot>_<hash>, plus a manifest per stage
runs.jsonl             one line per model call, cache hit, fallback and assembly
```

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `FileNotFoundError [WinError 2]` | FFmpeg is not installed or not on PATH: install it and open a new terminal |
| `Fontconfig error` | Fixed in this repo by the bundled font in `assets/fonts/` |
| `CERTIFICATE_VERIFY_FAILED` | Company HTTPS inspection: `truststore` (in requirements) uses the OS certificate store |
| `HTTP 429` from Gemini TTS | Free tier is 3 requests/min and 10/day; the stage waits 21 s between calls |
| `FILM LENGTH … outside 60-90s` | Shorten narration lines in `storyboard.json` |

## Limits of this version

- The score is a synthesised pad, not an ACE-Step composition.
- The mother does not look like the same person across shots (FAILURES 11).
- A short glitch remains at the end of each narration line (FAILURES 9).

## What it costs

All free tiers; measured calls, latency and limits in [COSTS.md](COSTS.md). The binding limit was
the TTS free tier (10 requests a day), not GPU time.

## Documents

| File | Contents |
|---|---|
| [DESIGN.md](DESIGN.md) | Audience and intent, both user tests, what changed because of them |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Stages, contracts, caching, failure handling |
| [EXPERIMENTS.md](EXPERIMENTS.md) | Hypothesis → change → result, with measurements |
| [FAILURES.md](FAILURES.md) | What broke, what I tried, what fixed it |
| [COSTS.md](COSTS.md) | Free-tier limits, latency, cost |
| [ETHICS.md](ETHICS.md) | Consent, licences, labelling |
| [REPORT.md](REPORT.md) | The submitted report |

Made with AI: images, voice and code were generated or written with AI tools and directed, tested
and edited by me. See ETHICS.md for consent, licences and labelling.
