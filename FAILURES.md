# Failures

What broke, what I tried, what fixed it. Add an entry the moment something breaks; link the
`runs.jsonl` line (`status: error` or `fallback`).

| # | When | What broke | What I tried | What fixed it / workaround | Evidence |
|---|---|---|---|---|---|
| 1 | | TODO (e.g. a model ID in the brief no longer existed) | | | |

## Known risks going in

- Model IDs change. `GEMINI_TTS_MODEL` and `CF_IMAGE_MODEL` in `.env` override the storyboard.
- Wan 2.2 on a T4 is slow and may run out of memory; Ken Burns is the fallback for every shot.
- Amharic TTS may mispronounce names (ምሁር ገዳም) and the proverb; a native speaker checks every line.
- The narration is 158 Amharic words; if the film runs over 90 s, lines must be shortened.
