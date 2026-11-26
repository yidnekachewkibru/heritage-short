"""Validate storyboard.json. Every stage does this too; this script prints a summary."""
import sys
from common import StoryboardError, load_storyboard

try:
    sb = load_storyboard()
except StoryboardError as e:
    sys.exit(str(e))
words = sum(len(s["narration"]["text"].split()) for s in sb["shots"])
print(f"storyboard OK: {len(sb['shots'])} shots, {words} narration words, language={sb['language']}")
for s in sb["shots"]:
    print(f"  {s['id']} {s['shot_size']:<13} {s['reason']}")
