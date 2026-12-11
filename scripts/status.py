#!/usr/bin/env python3
"""Print today's dashboard from job_registry.json + state.json.

Distinct reqs and submission events are reported separately — they are
different numbers and conflating them is the most common counting error
in this workflow (see docs/reconciliation.md).

Usage: python3 scripts/status.py
"""
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        print(f"missing {name} — copy the .example file first")
        sys.exit(1)
    return json.load(open(p))


reg = load("job_registry.json")
state = load("state.json")
entries = {k: v for k, v in reg.items() if not k.startswith("_")}

counts = Counter(v.get("status", "?") for v in entries.values())
print(f"distinct reqs in registry: {len(entries)}")
for s in ("submitted", "pending", "rejected", "withdrawn", "expired", "dropped", "blocked"):
    if counts.get(s):
        print(f"  {s}: {counts[s]}")
for s, n in sorted(counts.items()):
    if s not in ("submitted", "pending", "rejected", "withdrawn", "expired", "dropped", "blocked"):
        print(f"  {s}: {n}")

print(f"last radar: {state.get('last_radar_date')}")
print(f"last batch: {state.get('last_batch')}")
totals = state.get("totals", {})
if totals:
    print("state totals (verify against Gmail weekly): "
          f"distinct={totals.get('distinct_reqs_submitted')} "
          f"events={totals.get('submission_events')} "
          f"rejections={totals.get('rejections')} "
          f"pending={totals.get('pending')}")

blocked = state.get("blocked", [])
if blocked:
    print(f"blocked ({len(blocked)}):")
    for b in blocked:
        print(f"  - {b.get('company')} {b.get('req_id')}: {b.get('reason')} (since {b.get('since')})")

backlog = state.get("awaiting_approval_backlog", [])
if backlog:
    print(f"awaiting approval / re-verify ({len(backlog)}): {', '.join(map(str, backlog))}")
