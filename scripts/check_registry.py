#!/usr/bin/env python3
"""Check a req against the registry before proposing / submitting.

Usage:
    python3 scripts/check_registry.py job_registry.json --req examplecorp_REQ0000
    python3 scripts/check_registry.py job_registry.json --totals
    python3 scripts/check_registry.py job_registry.json --list-rejected

Rules (PLAYBOOK.md §2, §7):
  - a req already submitted -> do not propose again (dedup)
  - a req already rejected -> permanently excluded, never re-apply
  - totals are reported BOTH ways: distinct reqs vs submission events.
    This script only counts registry entries; if you applied to the same
    req twice, record both events in the per-job folder and count them
    separately when you reconcile (see docs/reconciliation.md).
"""
import argparse
import json
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("registry")
    ap.add_argument("--req")
    ap.add_argument("--totals", action="store_true")
    ap.add_argument("--list-rejected", action="store_true")
    args = ap.parse_args()

    reg = json.load(open(args.registry))
    entries = {k: v for k, v in reg.items() if not k.startswith("_")}

    if args.req:
        e = entries.get(args.req)
        if e is None:
            print(f"OK: {args.req} not in registry — no prior submission or rejection on record")
            print("Still check Gmail for this company/req before proposing (see docs/reconciliation.md).")
            return 0
        status = e.get("status")
        if status == "rejected":
            print(f"EXCLUDED: {args.req} was rejected ({e.get('rejected_date')}) — do not re-apply")
            return 2
        if status in ("submitted", "pending"):
            print(f"DEDUP: {args.req} already {status} ({e.get('submitted_date')}) — do not propose again")
            return 2
        print(f"HOLD: {args.req} status={status} — check notes before proposing: {e.get('notes', '')}")
        return 0

    if args.list_rejected:
        for k, v in entries.items():
            if v.get("status") == "rejected":
                print(f"{k}\t{v.get('title')}\trejected {v.get('rejected_date')}")
        return 0

    if args.totals:
        by_status = {}
        for v in entries.values():
            by_status[v.get("status", "?")] = by_status.get(v.get("status", "?"), 0) + 1
        print(f"distinct reqs in registry: {len(entries)}")
        for s, n in sorted(by_status.items()):
            print(f"  {s}: {n}")
        print("Note: distinct reqs != submission events if any req was applied to twice.")
        print("Reconcile submission events against Gmail confirmations (docs/reconciliation.md).")
        return 0

    print("pass --req, --totals, or --list-rejected")
    return 1


if __name__ == "__main__":
    sys.exit(main())
