"""Change values in storyboard.json from the command line, then validate.

  python pipeline/sb_set.py "shots.s03.keyframe.prompt=On a woven mat ..." "shots.s03.characters=child"
  python pipeline/sb_set.py mix.voice_trim_end_ms=400

Paths use dots; a shot is addressed by its id (shots.s03). Numbers and true/false are converted;
"characters" takes a comma-separated list. All changes are applied together and validated; if the
result is invalid nothing is written.
"""
import json
import sys

from common import STORYBOARD, StoryboardError, load_storyboard


def convert(key, raw):
    if key == "characters":
        return [c.strip() for c in raw.split(",") if c.strip()]
    if key == "lines":
        return [c.strip() for c in raw.split("|") if c.strip()]
    if raw in ("true", "false"):
        return raw == "true"
    try:
        return int(raw)
    except ValueError:
        try:
            return float(raw)
        except ValueError:
            return raw


def set_path(doc, path, raw):
    keys = path.split(".")
    node = doc
    for k in keys[:-1]:
        if isinstance(node, list):
            node = next(s for s in node if s.get("id") == k)
        else:
            node = node.setdefault(k, {})
    old = node.get(keys[-1])
    node[keys[-1]] = convert(keys[-1], raw)
    return old


if len(sys.argv) < 2:
    sys.exit(__doc__)
original = STORYBOARD.read_text(encoding="utf-8")
doc = json.loads(original)
changes = []
for arg in sys.argv[1:]:
    if "=" not in arg:
        sys.exit(f"expected path=value, got: {arg}")
    path, raw = arg.split("=", 1)
    try:
        old = set_path(doc, path, raw)
    except StopIteration:
        sys.exit(f"no shot with that id in: {path}")
    changes.append((path, old, doc))
STORYBOARD.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
try:
    load_storyboard()
except StoryboardError as e:
    STORYBOARD.write_text(original, encoding="utf-8")
    sys.exit(f"not saved, the result would be invalid:\n{e}")
for path, old, _ in changes:
    print(f"{path}: {str(old)[:60]!r} -> {sys.argv[1:][changes.index((path, old, _))].split('=', 1)[1][:60]!r}")
print("storyboard.json saved and valid")
