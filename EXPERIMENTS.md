# Experiments

Format: hypothesis → change (one variable at a time) → result (with evidence) → decision.
Evidence is in `runs.jsonl` (stage, shot id, input hash) and in the files under `outputs/`.
Rows marked **Not run** were planned and are kept so the plan stays visible.

| # | Hypothesis | Change | Result | Decision |
|---|---|---|---|---|
| 1 | A plain-language style instruction sent with the text makes the Amharic narration warmer (the brief suggests this) | s01, voice Sulafat. v1: instruction, blank line, text. v2: `Say in Amharic, in a warm, calm, gentle voice…: <text>` (Google's documented form). v3: Amharic text only | v1: **22.6 s**, the English instruction was read aloud before the Amharic. v2: **15 s**, still read aloud. v3: **7 s**, Amharic only | Send the text only (`style_instruction: ""`). Warmth has to come from the voice choice. The suggested practice did not work for Amharic with this model |
| 2 | An adult voice fits the narrator better than Sulafat (radio-cut tester: "the voice sounds like a girl") | s01 said by Algieba, Charon, Umbriel, Gacrux (`pipeline/voice_test.py`) | Algieba **8.3 s, -14.1 LUFS, 2.17 words/s**. Charon **9.2 s, -19.4 LUFS, 1.96 words/s**. Umbriel and Gacrux: **blocked**, HTTP 429 daily quota (FAILURES 8) | Kept Sulafat for this film: switching voice needs 9 new TTS calls and the free tier allows 10 a day. Switch to the preferred adult voice after the quota resets |
| 3 | Levelling every line to the same loudness removes the "voice changes from shot to shot" effect (tester feedback 1) | Measure each line's integrated loudness, apply a fixed gain to reach -16 LUFS before mixing (was: one loudness pass over the whole voice track) | Before levelling, the 9 lines ranged from **TODO** to **TODO** LUFS (table printed by `python pipeline/narration.py`, pasted below). After: all lines at -16 LUFS by construction. **Listening result: the volume now sounds even across all lines** | Keep per-line levelling |
| 4 | Short fades and gentler ducking remove the "radio signal cut" glitch between lines (tester feedback 2) | 30 ms fade in/out on every line; music bed lowered from -22 to -26 LUFS; ducking ratio 6 → 3, attack 300 → 400 ms, release 1500 → 1200 ms | **The glitch is still there.** Fades alone did not fix it, so the clicks at the edges of each line were not the (only) cause | Isolate the cause (row 4b) |
| 4b | The glitch comes from the music being ducked (pumping up in the gaps, cut down when each line starts), not from the voice files | Same narration, three mixes: `radio_cut.mp4` (ducked), `radio_cut_voice_only.mp4` (no music), `radio_cut_no_duck.mp4` (music steady at -30 LUFS, no ducking) | **TODO**: in which files do you hear the glitch? | **TODO**. If only in the ducked file: set `"mix": {"duck": false}` in storyboard.json. If also in voice-only: the cause is inside the TTS files (trim their edges) |
| 5 | Speaking rate differs between lines enough to be noticed (tester feedback 4) | Log words per second for every line | Range **TODO**–**TODO** words/s (table below) | **TODO**: keep, or shorten the fastest/slowest line |
| 6 | Repeating the full character description in every prompt keeps the mother consistent | s02 and s07 with the full description vs "the mother" | Not run | |
| 7 | Changing only the seed fixes a bad keyframe faster than rewording | s08 (hands) with three seeds | Not run. Note: FLUX.1 schnell on Workers AI does not accept a seed (FAILURES 6), so a "seed" change only forces a new random image | |
| 8 | A detailed ACE-Step caption gives a calmer underscore than a short one | cue c1, full caption vs "Ethiopian instrumental, calm" | Not run | |
| 9 | Of three score candidates, the one without a lead melody sits best under the voice | seeds 7, 8, 9 under the narration | Not run | |
| 10 | Showing a still with a slow move is enough for the smoke shot; a Wan 2.2 clip is not needed | s01 Ken Burns vs Wan clip | Not run | |

## Per-line narration table (evidence for rows 3 and 5)

Paste the output of `python pipeline/narration.py` (cached, no API calls) here:

```
TODO
```

## What the experiments taught me

- The cheapest experiments were the most useful: three TTS calls on one line (row 1) cut s01 from 22.6 s to 7 s and saved the film from running over 90 s.
- On the free tier every TTS experiment costs one of ten daily calls, so experiments have to be chosen, not run freely (row 2).
