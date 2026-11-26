PY ?= python

.PHONY: setup validate smoke narration music radio keyframes shots film mock costs clean-build

setup:            ## install Python dependencies (FFmpeg must already be installed)
	$(PY) -m pip install -r requirements.txt

validate:         ## check storyboard.json against the schema
	$(PY) pipeline/validate.py

smoke:            ## call each provider once and log latency
	$(PY) pipeline/smoke_test.py

narration: validate
	$(PY) pipeline/narration.py

music: validate
	$(PY) pipeline/music.py

radio: narration music   ## narration over music on a black screen, for the first user test
	$(PY) pipeline/assemble.py radio

keyframes: validate
	$(PY) pipeline/keyframes.py

shots: narration keyframes
	$(PY) pipeline/shots.py

film: narration keyframes shots music   ## the whole pipeline: both aspect ratios in outputs/final/
	$(PY) pipeline/assemble.py film

mock:             ## run the whole pipeline with placeholder media, no API keys needed
	HERITAGE_MOCK=1 $(MAKE) film

costs:            ## Markdown table of calls, latency and cost from runs.jsonl
	$(PY) pipeline/costs.py

clean-build:
	rm -rf outputs/build
