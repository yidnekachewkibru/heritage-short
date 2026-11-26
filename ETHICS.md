# Ethics: consent, licences, labelling

## Real people in this film

| Person | How they appear | Consent |
|---|---|---|
| My mother | As a stylised, hand-painted illustration from a text description. No photograph of her was used. Her proverb is quoted. | **TODO before posting:** date, how it was given (voice note / message / in person), what she agreed to. |
| My father | As a stylised illustration from a text description. No photograph used. He is the intended audience. | **TODO:** date, how, what he agreed to. |
| Me (narrator) | My words, read by a stock Gemini TTS voice. My face and my own voice do not appear. | I consent. |

What each person was told: this is a short AI-illustrated film of our family story; the pictures
are generated illustrations, not photos; it will be posted publicly with an AI label; these are the
narration lines about you (read to them). They can ask for it to be taken down at any time.

No voice was cloned. No photograph of a family member was sent to any model.

## Licences

| Component | Model | Licence / terms | Note |
|---|---|---|---|
| Narration | Gemini Flash TTS | Gemini API terms | Free-tier inputs may be used to improve Google products; only the narration text was sent |
| Keyframes | FLUX.1 schnell | Apache 2.0 | Via Cloudflare Workers AI terms |
| Moving shots | Wan 2.2 TI2V-5B | Apache 2.0 | Only if clips were generated; otherwise FFmpeg |
| Music | ACE-Step 1.5 | MIT; outputs usable commercially | |
| Edit | FFmpeg | LGPL/GPL | Tool only |
| Subtitle font | DejaVu Sans | Bitstream Vera / public-domain additions | |

**TODO:** confirm each licence on the model's page on the day you generate, and note the date.

## Labelling

- The film ends with a visible end card: "Made with AI", listing the models.
- The public post has the platform's AI-content label switched on.
- Provenance marks (SynthID, C2PA) are left intact; the pipeline does not strip metadata on purpose.

## Style and private data

The style is described by qualities (hand-painted gouache, earth palette), not by any artist's
name. Prompts contain the village name and generic descriptions only: no full names, no addresses,
no contact details.
