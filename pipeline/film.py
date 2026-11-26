"""One command for the whole pipeline, on any OS (no make needed):

    python pipeline/film.py          # narration, keyframes, shots, music, then both films
    python pipeline/film.py radio    # narration and music, then the radio cut

Each stage reads storyboard.json and its cache, so only what changed is regenerated. With the
committed outputs/ folder a clean clone re-renders the film without any API key.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
mode = sys.argv[1] if len(sys.argv) > 1 else "film"
stages = ["validate", "narration", "music"] if mode == "radio" else ["validate", "narration", "keyframes", "shots", "music"]
for stage in stages:
    print(f"\n=== {stage} ===", flush=True)
    if subprocess.run([sys.executable, str(HERE / f"{stage}.py")]).returncode != 0:
        sys.exit(f"stage {stage} failed")
print(f"\n=== assemble {mode} ===", flush=True)
sys.exit(subprocess.run([sys.executable, str(HERE / "assemble.py"), mode]).returncode)
