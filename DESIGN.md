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
| 1 | "The voice changes a little on each shot, from s01 to the end" | Tsion, Endeshaw, Tagele (group feedback) | Each line is a separate TTS call, and the lines came back at different loudness | Every line is now measured and levelled to -16 LUFS before mixing (EXPERIMENTS 3) |
| 2 | "There is a glitch when the next voice comes, like a radio signal cutting out during the news" | Tsion, Endeshaw, Tagele (group feedback) | Lines started and stopped abruptly (clicks), and the music was ducked hard (ratio 6) the moment each line began | 30 ms fade in/out on each line; music bed lowered to -26 LUFS; ducking ratio 6 → 3, attack 400 ms (EXPERIMENTS 4). **The glitch remained.** A voice-only version still had it, so the music was not the cause (EXPERIMENTS 4b). Next I filled the dead silence between lines with quiet room tone and 150 ms fade-outs: dead-silence gaps 10 → 0, but the glitch is **still audible and unresolved** (EXPERIMENTS 4c–4d, FAILURES 9) |
| 3 | "The voice sounds like a girl" | Tsion, Endeshaw, Tagele (group feedback) | Voice "Sulafat" sounds young for an adult remembering | Compared adult voices on s01 (EXPERIMENTS 2). Switching is blocked tonight by the TTS daily quota (FAILURES 8); kept Sulafat and will switch after the quota resets |
| 4 | "The speed of the reading doesn't match the loudness" | Tsion, Endeshaw, Tagele (group feedback) | Lines differ in both level and pace | Levelling fixes the level (lines ranged -17.8 to -14.5 LUFS before). Pace varies 1.72–2.47 words/s; left as is for now (EXPERIMENTS 5) |

**What I learned:** listeners described pipeline problems (levels, hard joins, ducking) as problems
with the voice. The level problem was fixed in the mix without a single new TTS call; the glitch
needed a second, more careful test because my first explanation (clicks at the edges) was wrong.

**What changed in the pipeline and storyboard:** per-line levelling, fades and gentler ducking in
`pipeline/assemble.py`; the `voice.style_instruction` is empty (EXPERIMENTS 1). See the commit history (`git log`).

## User test 2: near-final cut

- **Date and how it was shared:** 26 Nov 2026, `outputs/final/film_9x16.mp4` (all nine shots as
  keyframes with slow camera moves, levelled narration, room tone, placeholder music, subtitles,
  end card) sent on WhatsApp.
- **Who:** my father (the audience the film is made for), Endeshaw (colleague), Tsion (my wife),
  Tagele (friend).

| Question | My father | Endeshaw | Tsion | Tagele |
|---|---|---|---|---|
| Did the mother look like the same person throughout? | "Not even close" | "Not much" | "Not even close" | "Not sure" |
| Could you read the subtitles on your phone? | Yes | Yes | Yes | Yes |
| Was the music too loud under the voice? | Normal | No | A little bit | No |
| What did you feel at the end? | Happy and excited | "The magic of technology" | "Nice work" | "You are doing good" |
| One thing to change? | "In the future, maybe when I get time, I will properly narrate the story" | The pictures | The narration | Nothing |

**What I learned:**
- The film reached its intended feeling for its one real audience member: he was happy and excited,
  not hurt. The "missed, not blamed" intent held.
- Subtitles and the music level work: 4 of 4 could read the subtitles, 3 of 4 found the music fine.
- Character consistency failed badly: 3 of 4 said the mother did not look like the same person
  ("not even close" twice), and the fourth was not sure. FLUX.1 schnell on Workers AI takes no reference image and no
  seed, so every shot draws a new face from text alone.
- He wants to tell the story in his own voice. A real family voice matters more to him than any
  generated picture; that is the clearest direction for the next version (and needs his recorded
  consent, see ETHICS.md).

**What I changed because of it:** the mother is now drawn from the side or from behind with the white
netela over her hair in every shot, so the netela, not her face, identifies her (EXPERIMENTS 11).
Changed `characters.mother`, `shots.s02.keyframe.prompt` and `shots.s07.keyframe.prompt`.
See the commit history (`git log`).
