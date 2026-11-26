# Design

## Audience and intent (written before generating anything)

- **Who:** my father. He was a trader in the city and came home to Mihur Gedam only to visit.
- **Where he watches:** on his phone, probably sent over a messaging app; vertical, maybe without
  headphones. So: Amharic narration he can follow by ear, large subtitles for others in the family.
- **What he should feel:** that he was missed, not blamed; that my mother's daily work held our
  home together; that I am grateful to both of them.
- **Logline:** a grown child shows a travelling father the quiet mornings in Mihur Gedam, where a
  mother's daily work held their home together, and thanks them both.

## Choices that follow from the audience

- One place, three people, never more than two on screen: fewer consistency problems.
- Hand-painted illustration, not photorealism: it is a memory, and it avoids imitating real faces.
- The film opens and closes on the same house and woodsmoke (the motif).
- The last shot does not show me. It returns to the house while I speak to him directly.

## Why each shot exists

The reason for every shot is stored in `storyboard.json` (`shots[].reason`) and printed by
`make validate`.

## User test 1: radio cut

- **Date and how it was shared:** 26 Nov 2026, `outputs/final/radio_cut.mp4` (Amharic narration over a
  placeholder pad, English subtitles, black screen) sent on WhatsApp.
- **Who:** Tsion (my wife), Endeshaw (a colleague), Tagele (a friend). The intended audience is my
  father; these three were the people I could reach on the day, so they stand in for him. For the
  near-final cut I will try to include my father or a relative of his generation.

| # | What they said | Who | What I think caused it | What I changed |
|---|---|---|---|---|
| 1 | "The voice changes a little on each shot, from s01 to the end" | Tsion / Endeshaw / Tagele (TODO: who) | Each line is a separate TTS call, and the lines came back at different loudness | Every line is now measured and levelled to -16 LUFS before mixing (EXPERIMENTS 3) |
| 2 | "There is a glitch when the next voice comes, like a radio signal cutting out during the news" | Tsion / Endeshaw / Tagele (TODO: who) | Lines started and stopped abruptly (clicks), and the music was ducked hard (ratio 6) the moment each line began | 30 ms fade in/out on each line; music bed lowered to -26 LUFS; ducking ratio 6 → 3, attack 400 ms (EXPERIMENTS 4). **The glitch remained.** A voice-only version still had it, so the music was not the cause (EXPERIMENTS 4b). Next I filled the dead silence between lines with quiet room tone and 150 ms fade-outs: dead-silence gaps 10 → 0, but the glitch is **still audible and unresolved** (EXPERIMENTS 4c–4d, FAILURES 9) |
| 3 | "The voice sounds like a girl" | Tsion / Endeshaw / Tagele (TODO: who) | Voice "Sulafat" sounds young for an adult remembering | Compared adult voices on s01 (EXPERIMENTS 2). Switching is blocked tonight by the TTS daily quota (FAILURES 8); kept Sulafat and will switch after the quota resets |
| 4 | "The speed of the reading doesn't match the loudness" | Tsion / Endeshaw / Tagele (TODO: who) | Lines differ in both level and pace | Levelling fixes the level (lines ranged -17.8 to -14.5 LUFS before). Pace varies 1.72–2.47 words/s; left as is for now (EXPERIMENTS 5) |

**What I learned:** listeners described pipeline problems (levels, hard joins, ducking) as problems
with the voice. The level problem was fixed in the mix without a single new TTS call; the glitch
needed a second, more careful test because my first explanation (clicks at the edges) was wrong.

**What changed in the pipeline and storyboard:** per-line levelling, fades and gentler ducking in
`pipeline/assemble.py`; the `voice.style_instruction` is empty (EXPERIMENTS 1). Commit: **TODO** (hash).

## User test 2: near-final cut

**TODO: fill in with real responses.**

- Date and how it was shared:
- Who (3+ people):

| Question | Person 1 | Person 2 | Person 3 |
|---|---|---|---|
| Did the mother look like the same person throughout? | | | |
| Could you read the subtitles on your phone? | | | |
| Was the music too loud under the voice? | | | |
| What did you feel at the end? | | | |
| One thing to change? | | | |

**What I learned:**

**What I changed** (commit hash):
