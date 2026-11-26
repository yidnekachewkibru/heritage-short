# Runbook for tonight (delete this file before you submit, or keep it as your notes)

Every step that calls a real model has NOT been run by the person who wrote this code; only the
placeholder (mock) path was tested. Expect the first real call of each provider to need a fix.
Write each fix in FAILURES.md as it happens: that is graded.

## 0. Setup (15 min)
1. `make setup`, then `cp .env.example .env` and add GEMINI_API_KEY, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN.
2. `make mock` to prove FFmpeg and Python work on your machine. Then `rm -rf outputs runs.jsonl`.
3. `git init`, commit, push to a public GitHub repo. Check `.env` is NOT in `git status`.
4. Message your mother and father for consent now (see ETHICS.md). Save their replies.
5. `make smoke`. If a model ID is rejected, look up the current ID in AI Studio / the Cloudflare
   model catalogue and set GEMINI_TTS_MODEL or CF_IMAGE_MODEL in `.env`. Log it in FAILURES.md.

## 1. Radio cut and first test (45 min)
1. `make narration SHOT=s01` and listen. If the voice name is rejected, pick one from the Gemini TTS
   docs and change `voice.voice_name` in storyboard.json.
2. `make radio`, listen to all of it. Check ምሁር ገዳም and the proverb are pronounced right.
3. Send `outputs/final/radio_cut.mp4` to 3 people. Ask the five questions in DESIGN.md.
4. Write their answers in DESIGN.md, change storyboard.json, commit ("storyboard: changes after radio test").

## 2. Pictures and music (90 min)
1. `make keyframes`. Look at every image in outputs/refs and outputs/keyframes: faces, hands, the netela.
2. For a bad one, change that shot's `seed` (or prompt) and rerun `make keyframes SHOT=s0X`. Max 3 tries.
   Each try is an experiment: note it in EXPERIMENTS.md.
3. Kaggle: follow kaggle/README.md for ACE-Step (3 candidates). Start this early; it runs while you do step 1–2.
4. Wan 2.2 only if there is time. Ken Burns already covers every shot.

## 3. Film and second test (45 min)
1. `make film`. Watch both files on your phone, with the phone speaker.
2. If it says the length is over 90 s, shorten the longest narration lines or lower `pause_after_s`.
3. Send the 9:16 file to 3 people; record answers in DESIGN.md; change something; `make film`; commit.

## 4. Documents (60 min)
1. `make costs` and paste into COSTS.md. Fill every TODO in DESIGN, EXPERIMENTS, FAILURES, COSTS, ETHICS.
2. Write the report from REPORT_TEMPLATE.md; export as PDF.
3. Commit outputs/ and runs.jsonl too. Clean-clone test: clone into a new folder, `make setup`, copy `.env`, `make film`.

## 5. Walkthrough, post, submit (45 min)
1. Record (max 5 min): the diagram in ARCHITECTURE.md; one hard decision; then change one keyframe
   prompt, run `make film`, and show `tail -n 12 runs.jsonl`: one new keyframe call, the rest cache_hit.
2. Post the 9:16 film with the AI label on; write the post yourself.
3. Upload both MP4s and the walkthrough where they open without a login. Test in a private window.
4. Submit Assignment 1 (repo link + report) and Assignment 2 (9:16 link + 16:9, walkthrough, post).
