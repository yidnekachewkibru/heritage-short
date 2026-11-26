# Experiments

Format: hypothesis → change (one variable, seed fixed) → result (with evidence) → decision.
**Results are filled in only after running the experiment.** The log lines in `runs.jsonl` are the
evidence; quote shot ids and hashes.

| # | Hypothesis | Change | Result | Decision |
|---|---|---|---|---|
| 1 | A style instruction ("warm, calm, unhurried") improves the Amharic narration more than switching voice | s01 with and without the style instruction, same voice | TODO | TODO |
| 2 | A different voice suits an adult remembering better | s01 with voice A vs voice B | TODO | TODO |
| 3 | The proverb in s07 is mispronounced unless respelled or punctuated | s07 as written vs with commas / respelling; native speaker listens | TODO | TODO |
| 4 | Repeating the full character description in every prompt keeps the mother consistent | s02 and s07 with the description vs with only "the mother" | TODO | TODO |
| 5 | A reference image (FLUX.2 klein) is more consistent than text only (FLUX.1 schnell) | s02, s03, s07 with each model, same seeds | TODO | TODO |
| 6 | Seed matters more than wording for hands | s08 with seeds 1007, 1008, 1009, same prompt | TODO | TODO |
| 7 | Showing the child from behind (s04) avoids face drift | s04 from the front vs from behind | TODO | TODO |
| 8 | A detailed ACE-Step caption gives a calmer underscore than a short one | cue c1: full caption vs "Ethiopian instrumental, calm" | TODO | TODO |
| 9 | Of three score candidates, the one without a lead melody sits best under the voice | seeds 7, 8, 9; listened under narration | TODO | TODO |
| 10 | Ducking with ratio 6 is enough; a higher ratio pumps | assemble with ratio 6 vs 12, listen on a phone speaker | TODO | TODO |
| 11 | A Wan 2.2 clip is preferred over Ken Burns for the smoke shot | s01 as a Wan clip vs Ken Burns, shown to 3 people | TODO | TODO |
| 12 | Subtitles under the picture (9:16) read better than over it | 9:16 export with MarginV 390 vs 120 | TODO | TODO |

## Notes per experiment

Write two or three lines for each one you ran: what you heard or saw, who judged it, and the
`runs.jsonl` lines (shot id + input hash) that show both variants.
