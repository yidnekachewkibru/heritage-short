"""Summarise runs.jsonl into a Markdown table of calls, latency and list-price cost per stage."""
import collections
import json

from common import PRICES, RUNS

rows = [json.loads(line) for line in RUNS.read_text(encoding="utf-8").splitlines() if line.strip()] if RUNS.exists() else []
by = collections.defaultdict(list)
for r in rows:
    by[(r["stage"], r["provider"], r["model"])].append(r)
print("| Stage | Provider | Model | Calls ok | Cache hits | Errors | Fallbacks | Mean latency (s) | Max latency (s) | GPU min | List-price cost (USD) |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for (stage, prov, model), rs in sorted(by.items()):
    ok = [r for r in rs if r["status"] == "ok"]
    lat = [r["latency_s"] for r in ok] or [0]
    gpu = sum((r.get("gpu_s") or 0) for r in rs) / 60
    cost = sum(r.get("cost_usd_list_equiv", 0) for r in rs) + gpu / 60 * PRICES["gpu_t4_per_hour"]
    count = lambda s: sum(r["status"] == s for r in rs)
    print(f"| {stage} | {prov} | {model} | {len(ok)} | {count('cache_hit')} | {count('error')} | {count('fallback')} | "
          f"{sum(lat) / len(lat):.2f} | {max(lat):.2f} | {gpu:.1f} | {cost:.4f} |")
print(f"\nTotal log lines: {len(rows)}")
