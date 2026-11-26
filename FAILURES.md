# Failures

What broke, what I tried, what fixed it. Evidence is in `runs.jsonl` (lines with `status: error` or
`fallback`) and in the commit history (each fix is one commit).

| # | What broke | What I tried | What fixed it / workaround | Evidence |
|---|---|---|---|---|
| 1 | `FileNotFoundError: [WinError 2]` on the first mock run (Windows) | Read the traceback: Python could not start `ffmpeg` | FFmpeg was not installed. `winget install Gyan.FFmpeg`, then a **new** terminal so PATH updates | — |
| 2 | Mock keyframes failed: `Fontconfig error: Cannot load default config file` | The Windows FFmpeg build has no font configuration, so `drawtext` (and later subtitles, end card) could not find any font | Bundled DejaVu Sans in `assets/fonts/` and passed it explicitly (`drawtext fontfile=`, `ass … fontsdir=`). Tested on Linux with fontconfig disabled | commit "Fix: bundle DejaVu Sans…" |
| 3 | Smoke test: Gemini text returned **HTTP 503** "model is currently experiencing high demand" | Checked the status code: 503 is a server overload, not a key problem | Transient. The pipeline retries 429/5xx three times with 2 s / 8 s / 30 s backoff | `runs.jsonl` smoke lines |
| 4 | Cloudflare calls failed: `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` | Printed the full error; the company network inspects HTTPS and Python does not trust the company certificate that Windows trusts | `truststore` makes Python use the Windows certificate store (verification stays on) | commit "Fix: trust the OS certificate store…" |
| 5 | Cloudflare token check returned **401 "Invalid API Token"** | The token starts with `cfat_` (an **account** token); I had checked it against the **user**-token endpoint | Verified at `/accounts/{account_id}/tokens/verify`: 200 active. The token was briefly pasted into a chat while debugging, so it was rolled: **TODO confirm** | — |
| 6 | Keyframes: **HTTP 400** "Additional or unevaluated properties '/seed' at '/' not allowed" | FLUX.1 schnell on Workers AI accepts only `prompt` and `steps` | Resend without the seed and log `seed_honoured: false`. Consequence: keyframes are not exactly reproducible; the cached file keeps an approved image, and changing a shot's seed forces a new random image for that shot only | `runs.jsonl` keyframes lines; commit "Fix: resend image request without seed…" |
| 7 | s01 narration was **22.6 s** for an 18-word line; then **15 s** | Listened: the English style instruction was spoken aloud before the Amharic, in both formats | Send the Amharic text only. s01 is now **7 s** | EXPERIMENTS 1; commit "Narration: allow an empty style instruction…" |
| 8 | Voice test: Gemini TTS **HTTP 429** "You exceeded your current quota" | Retries did not help. ai.dev/rate-limit showed Gemini 3.8 Flash TTS at **13/10 requests per day** and **8/3 per minute** | Daily quota exhausted until midnight Pacific (after the deadline). Added 21 s pacing between TTS calls (`pace("tts", 21)`). **Kept the existing Sulafat narration**: thanks to the cache, the radio cut was rebuilt with levelling and fades with **zero** new TTS calls | `runs.jsonl` experiment lines with `status: error`; COSTS.md limits |

| 9 | Testers heard a glitch "like a radio signal cutting out" each time a new line starts. **Unresolved** | (a) 30 ms fades on every line: still there. (b) Voice-only, ducked and steady-music mixes: glitch in all three, so not the music. (c) Room tone under the film + 150 ms fade-outs: dead-silence gaps 10 → 0 (`silencedetect`), music audible, glitch still there | Watching the full film I located it in the **last second** of every line. Trimming the last 400 ms did not remove it (EXPERIMENTS 4e). **Unresolved**; accepted to finish on time | EXPERIMENTS 4–4d; commits "Glitch remains…", "Fix radio-cut glitch: room tone…" |

| 10 | Keyframe s03 was "not correct at all" | The prompt asked FLUX.1 schnell for two people, an action and physical contact in one image | Rewrote it with one person (the child) and the mother present only through the netela edge (EXPERIMENTS 6) | runs.jsonl keyframes s03 (two hashes) |

| 11 | The mother looks like a different woman in each shot (3 of 4 near-final viewers, including my father) | Repeated the same character text and style block in every prompt; then hid her face (side and back views, netela over her hair) | **Not solved.** FLUX.1 schnell on Workers AI accepts neither a reference image nor a seed, so identity cannot be anchored. Documented; next step is a reference-image model or a LoRA | DESIGN.md test 2; EXPERIMENTS 11 |

## Lessons

- The binding constraint was not GPU time but the TTS free tier: 10 calls a day. The cache turned a
  blocking quota error into a non-event for everything already generated.
- Every external dependency failed once on a company Windows laptop (PATH, fonts, certificates,
  token type, model parameters). A placeholder mode (`HERITAGE_MOCK=1`) let me separate "my machine"
  problems from "provider" problems.
