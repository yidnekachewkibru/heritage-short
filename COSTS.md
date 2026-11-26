# Costs and measurements

All work ran on free tiers; the money cost was zero. The list-price column in `make costs`
(`python pipeline/costs.py`) uses the unit prices in `pipeline/common.py` (`PRICES`), which are
estimates to check against each provider's pricing page.

## Free-tier limits observed

| Provider / model | Limit I found | Used today | Date checked |
|---|---|---|---|
| Gemini 3.8 Flash TTS (narration) | **3 requests/min, 10K tokens/min, 10 requests/day** | 13/10 per day (exceeded), 8/3 per minute peak | 26 Nov 2026, ai.dev/rate-limit |
| Gemini 4 Hydrogen | 5 requests/min, 250K tokens/min, 20 requests/day | 2 | 26 Nov 2026 |
| Gemini 3.8 Flash (smoke test) | 5 requests/min, 250K tokens/min, 20 requests/day | 1 | 26 Nov 2026 |
| Cloudflare Workers AI (FLUX.1 schnell) | Daily free allowance; not exhausted (count in `runs.jsonl`) | about 15 images incl. retakes | 26 Nov 2026 |
| Kaggle GPU | Not used in this version (no Wan 2.2 or ACE-Step run) | 0 GPU minutes | |

What the limits meant in practice: one full narration pass is 9 TTS calls, so the free tier allows
**one** full pass a day plus one retake. Pacing of 21 s between calls keeps a pass under 3 calls a
minute (about 3 minutes for 9 lines).

## Per stage (from runs.jsonl)

### Pipeline Telemetry Summary

| Stage | Provider | Model | Calls ok | Cache hits | Errors | Fallbacks | Mean latency (s) | Max latency (s) | GPU min | List-price cost (USD) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| assemble | ffmpeg | ffmpeg | 12 | 0 | 0 | 0 | 158.17 | 535.77 | 0.0 | 0.0000 |
| experiment | gemini | gemini-3.8-flash-tts | 2 | 0 | 4 | 0 | 4.48 | 4.66 | 0.0 | 0.0000 |
| keyframes | cache | `@cf/black-forest-labs/flux-1-schnell` | 0 | 93 | 0 | 0 | 0.00 | 0.00 | 0.0 | 0.0000 |
| keyframes | cloudflare | `@cf/black-forest-labs/flux-1-schnell` | 19 | 0 | 0 | 0 | 4.20 | 12.21 | 0.0 | 0.0209 |
| music | cache | ffmpeg-temp-pad | 0 | 1 | 0 | 0 | 0.00 | 0.00 | 0.0 | 0.0000 |
| music | ffmpeg | ffmpeg-temp-pad | 0 | 0 | 0 | 1 | 0.00 | 0.00 | 0.0 | 0.0000 |
| narration | cache | gemini-3.8-flash-tts | 0 | 46 | 0 | 0 | 0.00 | 0.00 | 0.0 | 0.0000 |
| narration | gemini | gemini-3.8-flash-tts | 11 | 0 | 2 | 0 | 4.98 | 8.20 | 0.0 | 0.0126 |
| shots | cache | kenburns | 0 | 32 | 0 | 0 | 0.00 | 0.00 | 0.0 | 0.0000 |
| shots | ffmpeg | kenburns | 8 | 0 | 0 | 5 | 5.82 | 13.86 | 0.0 | 0.0000 |
| smoke | cloudflare | cloudflare-image | 0 | 0 | 1 | 0 | 0.00 | 0.00 | 0.0 | 0.0000 |
| smoke | gemini | gemini-text | 0 | 0 | 1 | 0 | 0.00 | 0.00 | 0.0 | 0.0000 |

* **Total log lines:** `238`
* **Total list-price cost:** `$0.0335`

## Measured so far

| Stage | Measurement |
|---|---|
| Narration (Gemini TTS) | 9 lines = **76.9 s** of audio (7.2–9.9 s per line); radio cut 88.0 s with gaps and end card |
| Voice test | Algieba 8.3 s, Charon 9.2 s for the same 18-word line |
| Assembly (FFmpeg, local) | about 1–2 minutes for both aspect ratios |
| GPU minutes | 0: every moving shot is an FFmpeg Ken Burns move on the CPU |

## Frontier comparison

No frontier lane (Omni Flash, Nano Banana, Lyria) was opened for this cohort, so no comparison.
