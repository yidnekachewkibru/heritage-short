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
| Cloudflare Workers AI (FLUX.1 schnell) | **TODO** (daily neuron allowance from the dashboard) | **TODO** images | |
| Kaggle GPU | **TODO** (hours/week shown on Kaggle) | **TODO** | |

What the limits meant in practice: one full narration pass is 9 TTS calls, so the free tier allows
**one** full pass a day plus one retake. Pacing of 21 s between calls keeps a pass under 3 calls a
minute (about 3 minutes for 9 lines).

## Per stage (from runs.jsonl)

Paste the output of `python pipeline/costs.py` here after the final run:

```
TODO
```

## Measured so far

| Stage | Measurement |
|---|---|
| Narration (Gemini TTS) | 9 lines = **76.9 s** of audio (7.2–9.9 s per line); radio cut 88.0 s with gaps and end card |
| Voice test | Algieba 8.3 s, Charon 9.2 s for the same 18-word line |
| Assembly (FFmpeg, local) | about 1–2 minutes for both aspect ratios |

## Frontier comparison

No frontier lane (Omni Flash, Nano Banana, Lyria) was opened for this cohort, so no comparison.
