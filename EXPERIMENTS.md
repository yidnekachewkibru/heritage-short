# Experiments

Format: hypothesis → change (one variable at a time) → result (with evidence) → decision.
Evidence is in `runs.jsonl` (stage, shot id, input hash) and in the files under `outputs/`.
Rows marked **Not run** were planned and are kept so the plan stays visible.

| # | Hypothesis | Change | Result | Decision |
|---|---|---|---|---|
| 1 | A plain-language style instruction sent with the text makes the Amharic narration warmer (the brief suggests this) | s01, voice Sulafat. v1: instruction, blank line, text. v2: `Say in Amharic, in a warm, calm, gentle voice…: <text>` (Google's documented form). v3: Amharic text only | v1: **22.6 s**, the English instruction was read aloud before the Amharic. v2: **15 s**, still read aloud. v3: **7 s**, Amharic only | Send the text only (`style_instruction: ""`). Warmth has to come from the voice choice. The suggested practice did not work for Amharic with this model |
| 2 | An adult voice fits the narrator better than Sulafat (radio-cut tester: "the voice sounds like a girl") | s01 said by Algieba, Charon, Umbriel, Gacrux (`pipeline/voice_test.py`) | Algieba **8.3 s, -14.1 LUFS, 2.17 words/s**. Charon **9.2 s, -19.4 LUFS, 1.96 words/s**. Umbriel and Gacrux: **blocked**, HTTP 429 daily quota (FAILURES 8) | Kept Sulafat for this film: switching voice needs 9 new TTS calls and the free tier allows 10 a day. Switch to the preferred adult voice after the quota resets |
| 3 | Levelling every line to the same loudness removes the "voice changes from shot to shot" effect (tester feedback 1) | Measure each line's integrated loudness, apply a fixed gain to reach -16 LUFS before mixing (was: one loudness pass over the whole voice track) | Before levelling, the 9 lines ranged from **-17.8 LUFS (s05) to -14.5 LUFS (s07)**, a 3.3 LU spread (table printed by `python pipeline/narration.py`, pasted below). After: all lines at -16 LUFS by construction. **Listening result: the volume now sounds even across all lines** | Keep per-line levelling |
| 4 | Short fades and gentler ducking remove the "radio signal cut" glitch between lines (tester feedback 2) | 30 ms fade in/out on every line; music bed lowered from -22 to -26 LUFS; ducking ratio 6 → 3, attack 300 → 400 ms, release 1500 → 1200 ms | **The glitch is still there.** Fades alone did not fix it, so the clicks at the edges of each line were not the (only) cause | Isolate the cause (row 4b) |
| 4b | The glitch comes from the music being ducked (pumping up in the gaps, cut down when each line starts), not from the voice files | Same narration, three mixes: `radio_cut.mp4` (ducked), `radio_cut_voice_only.mp4` (no music), `radio_cut_no_duck.mp4` (music steady at -30 LUFS, no ducking) | **The glitch is in all three, including voice-only**, and the placeholder music was inaudible in all of them. So ducking is **not** the cause; the problem is in the voice track itself | Hypothesis rejected. Look at the gaps between lines (row 4c) |
| 4c | The glitch is the drop from the TTS files' faint background hiss to digital silence in the gaps ("like a radio signal cutting out") plus the abrupt 30 ms line endings | Add a constant room-tone layer (brown noise, 60–900 Hz, -45 LUFS) under the whole film; fade-out per line 30 → 150 ms; music bed -26 → -22 LUFS so it is audible | Measured with `silencedetect` (below -70 dB for over 0.3 s): voice-only mix **10** dead-silence gaps; new mix **0**. **On the real narration: voice-only 10 gaps, new mix 0.** Music now audible. **But the glitch is still audible** | Keep room tone and 150 ms fade-outs (dead silence is gone, a real improvement). Hypothesis 4c rejected as the cause of the glitch |
| 4d | The glitch is a short noise burst at the start of each TTS file, longer than the 30 ms fade-in | Optional trim of the first 150 ms / last 100 ms of every line (`mix.voice_trim_start_ms`, `voice_trim_end_ms` in storyboard.json) | Not run. While watching the first full film I noticed the glitch is in the **last second** of every line, not the start | Replaced by row 4e |
| 4e | The glitch is a noise the TTS model leaves at the **end** of each file | Trim the last 400 ms of every line and fade out over 200 ms (`mix.voice_trim_end_ms=400`, `voice_fade_out_ms=200`); no new TTS calls | **Glitch not removed** | Hypothesis rejected. Trim reset to 0 so no final syllable is cut; glitch accepted for this version (FAILURES 9) |
| 5 | Speaking rate differs between lines enough to be noticed (tester feedback 4) | Log words per second for every line | **1.72 words/s (s08) to 2.47 words/s (s01)**: the fastest line is 44% faster than the slowest | Keep for this film: changing pace needs new TTS calls (quota) or time-stretching, which risks artefacts. Note for the next version: rewrite s08 shorter or s01 longer |
| 6 | A one-person prompt works where a two-person interaction failed | s03 first prompt: mother pounding coffee **and** the child holding her netela (two characters, an action and a contact). New prompt: only the child, beside the mortar and jebena, holding the netela edge that hangs in from out of frame | First prompt: **"not correct at all"** (my review of the keyframe). New prompt: **correct**, first try | Keep. Lesson: one subject per keyframe with a free fast model; show the second person through an object |
| 7 | Changing only the seed fixes a bad keyframe faster than rewording | s08 (hands) with three seeds | Not run. Note: FLUX.1 schnell on Workers AI does not accept a seed (FAILURES 6), so a "seed" change only forces a new random image | |
| 8 | A detailed ACE-Step caption gives a calmer underscore than a short one | cue c1, full caption vs "Ethiopian instrumental, calm" | Not run | |
| 9 | Of three score candidates, the one without a lead melody sits best under the voice | seeds 7, 8, 9 under the narration | Not run | |
| 10 | Showing a still with a slow move is enough for the smoke shot; a Wan 2.2 clip is not needed | s01 Ken Burns vs Wan clip | Not run | |

| 11 | Showing less of the mother's face makes her read as one person across shots, when the model cannot take a reference image (father: "not even close") | Mother described with the netela draped over her head; s02 seen from the side with her face turned down to the fire; s07 seen from behind and to the side | Near-final viewers on "same person throughout": "not much", "not even close", "not sure" (plus my father: "not even close"). Consistency is still not achieved | Not solved with prompt text alone. Next version: a model that accepts a reference image (FLUX.2 on Workers AI) or a small LoRA trained on the reference sheet |

## Per-line narration table (evidence for rows 3 and 5)

Paste the output of `python pipeline/narration.py` (cached, no API calls) here:

```
narration total: 76.9s across 9 shots
  s01:   7.3s   -15.4 LUFS  2.47 words/s
  s02:   8.7s   -16.8 LUFS  1.84 words/s
  s03:   7.2s   -16.6 LUFS  2.37 words/s
  s04:   8.0s   -15.2 LUFS  2.25 words/s
  s05:   9.4s   -17.8 LUFS  2.02 words/s
  s06:   8.5s   -16.5 LUFS  2.12 words/s
  s07:   8.2s   -14.5 LUFS  1.96 words/s
  s08:   9.9s   -17.5 LUFS  1.72 words/s
  s09:   9.8s   -16.7 LUFS  1.95 words/s
```
(Voice Sulafat, Amharic text only. Measured before levelling; the mix levels every line to -16 LUFS.)

## Dead-silence check (evidence for row 4c)

```
ffmpeg -hide_banner -i outputs/final/radio_cut_voice_only.mp4 -af "silencedetect=n=-70dB:d=0.3" -f null -
```
Count the `silence_start` lines: 10 gaps in the voice-only mix, 0 in the mix with room tone.

## What the experiments taught me

- Three explanations of the glitch were tested and rejected (clicks at line edges, ducking, dead
  silence); each fix improved something measurable but the glitch remained.
- My first two explanations of the glitch (clicks at line edges, then ducking) were wrong. The
  voice-only version proved it was not the music at all; measuring silence pointed to the gaps.
- The cheapest experiments were the most useful: three TTS calls on one line (row 1) cut s01 from 22.6 s to 7 s and saved the film from running over 90 s.
- On the free tier every TTS experiment costs one of ten daily calls, so experiments have to be chosen, not run freely (row 2).
