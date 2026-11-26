# What Held the House: report

**Repository:** https://github.com/yidnekachewkibru/heritage-short
**Film:** a 60–90 s Amharic short with English subtitles, 9:16 and 16:9, made with a five-stage pipeline around one contract file, `storyboard.json`.

## 1. What I set out to make, and for whom

A short film about my childhood in Mihur Gedam, Ethiopia, with my mother, while my father worked
as a trader in the city and came home only to visit. The audience is **my father**, watching on his
phone. I wanted him to feel that he was missed, not blamed; to see that my mother's daily work held
our home together; and to feel thanked. I wrote this in DESIGN.md before generating anything, and it
shaped the choices: one place, never more than two people on screen, a hand-painted look because it
is a memory, and a last shot that returns to the house instead of showing my face.

## 2. What I learned from my audience

**Radio cut (Tsion, Endeshaw, Tagele).** Four comments, none of which I had noticed myself: the
voice changed from line to line, there was a "radio signal cut" glitch at each new line, the voice
sounded like a girl, and the pace did not match the loudness. Measuring the lines explained the
first: they ranged from -17.8 to -14.5 LUFS. I added per-line loudness levelling, fades, gentler
ducking and room tone (EXPERIMENTS 3–4c). Testers had described mix problems as voice problems.

**Near-final cut (my father, Endeshaw, Tsion, Tagele).** All four could read the subtitles and three
found the music level fine. But three of four said the mother did not look like the same person,
my father most directly: "not even close". He also said he was happy and excited at the end, and
that one day he would like to narrate the story himself. That told me the intent landed with the one
person it was for, that consistency is the film's biggest weakness, and that the next version should
carry his real voice rather than a generated one.

**What changed because of them:** levelling, fades, room tone and ducking in the mix after test 1;
the mother redrawn from the side and from behind with the netela over her hair after test 2
(`characters.mother`, s02, s07 in `storyboard.json`; see the commit history).

## 3. The hardest problem, and how I worked on it

The glitch testers heard at every new line. I tested three explanations, each with a measurable
change: clicks at the edges (30 ms fades), the ducking of the music (voice-only, ducked and
steady-music versions; the glitch was in all three, so not the music), and dead silence between lines
(room tone took the dead-silence gaps from 10 to 0, measured with FFmpeg `silencedetect`). Each fix
improved something real, but the glitch remained. Watching the full film I located it in the last
second of every TTS line, and trimming 400 ms did not remove it either. **It is unresolved** in this
version (FAILURES 9). What I learned is to isolate before fixing: the voice-only version saved me from
tuning the music for an hour.

A second hard problem was the Gemini TTS free tier: **10 requests a day**. My voice comparison hit
13/10, so I could not switch to an adult voice tonight. The cache made this survivable: every line
already generated was reused, and all the mix fixes were made with zero new TTS calls.

## 4. Suggested practices, tested honestly

**A practice that beat my instinct: the radio cut before any pictures.** My instinct was to start with
images. The radio cut cost nine TTS calls and produced four concrete problems from three listeners,
all in the audio, all cheaper to fix before pictures existed. It also showed that the narration, not
the pictures, decides the film's length: s01 went from 22.6 s to 7 s once the TTS stopped reading my
instruction aloud, which kept the film under 90 s.

**A practice that did not work as suggested: a plain-language style instruction for the voice.** The
brief says a short instruction ("warm, calm, unhurried") usually improves a voice more than switching
voices. With Amharic text on this model, the English instruction was read aloud as part of the
narration, in both the free form and Google's documented `Say …:` form (EXPERIMENTS 1). Similarly, the
suggested fixed seed was not available: FLUX.1 schnell on Workers AI rejects a `seed` (FAILURES 6), so
"change one thing and keep the seed" could not be applied to images.

## 5. Beyond the floor

Modest, and measured rather than broad:
- **How Amharic behaves in Gemini TTS:** instructions are spoken, not followed; speaking rate varies
  from 1.72 to 2.47 words per second across lines; loudness varies by 3.3 LU between calls.
- **A measured diagnosis of a mix problem** with voice-only and steady-music variants and a
  dead-silence count, built into the pipeline (`assemble.py radio voice_only|no_duck`).
- **Tools:** `sb_set.py` edits and validates the storyboard from the command line;
  `voice_test.py` compares voices on one line and logs each call.

## 6. What I would build next

1. My father's own narration, recorded with his consent, replacing the TTS track; the pipeline already
   takes one audio file per shot.
2. Character consistency with a model that accepts a reference image, or a small LoRA on the
   reference sheet, measured with the same "same person throughout?" question.
3. An ACE-Step score in place of the placeholder pad, and the final test for the line-end glitch.
