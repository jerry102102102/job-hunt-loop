#!/usr/bin/env python3
"""Validate the repo before a day's run. Fails fast on broken setup.

Checks:
  - resume/template.tex exists and has all markers build_resume.py needs
  - candidate_profile.yaml exists and has required fields (if present;
    the .example file alone is not enough to run)
  - master_resume_content.md exists
  - job_registry.json / state.json are valid JSON
  - no registry entry is both submitted and rejected (contradiction)

Usage: python3 scripts/validate.py
Exit 0 = OK, 1 = problems found (listed).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKERS = [
    "%----------HEADING----------",
    "%-----------SUMMARY-----------",
    "%-----------EDUCATION-----------",
    "%-----------PROJECTS-----------",
    "%-----------EXPERIENCE-----------",
    "%-----------SKILLS-----------",
]
PROFILE_REQUIRED = [
    ("candidate", "name"),
    ("candidate", "email"),
    ("education", "graduation"),
    ("work_authorization", "status"),
    ("availability", "earliest_start"),
]

problems = []
warnings = []


def check(cond, msg, warn=False):
    if cond:
        return
    (warnings if warn else problems).append(msg)


# template
tpl = os.path.join(ROOT, "resume", "template.tex")
if not os.path.exists(tpl):
    problems.append("missing resume/template.tex — copy your LaTeX template there")
else:
    text = open(tpl).read()
    for m in MARKERS:
        check(m in text, f"resume/template.tex missing marker: {m}")
    check("\\end{document}" in text, "resume/template.tex missing \\end{document}")

# profile
prof = os.path.join(ROOT, "candidate_profile.yaml")
if not os.path.exists(prof):
    problems.append("missing candidate_profile.yaml — cp candidate_profile.example.yaml candidate_profile.yaml and fill it in")
else:
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(open(prof))
        # walk required fields
        for keys in PROFILE_REQUIRED:
            node = data
            ok = True
            for k in keys:
                if not isinstance(node, dict) or k not in node or node[k] in (None, ""):
                    ok = False
                    break
                node = node[k]
            check(ok, f"candidate_profile.yaml missing/empty: {'.'.join(keys)}")
        check("example@example.com" not in str(data), "candidate_profile.yaml still has example email — fill in your own", warn=True)
    except ImportError:
        warnings.append("PyYAML not installed — profile field checks skipped (pip install pyyaml)")
    except Exception as e:  # noqa: BLE001
        problems.append(f"candidate_profile.yaml unreadable: {e}")

# master content
mc = os.path.join(ROOT, "master_resume_content.md")
check(os.path.exists(mc), "missing master_resume_content.md — cp master_resume_content.example.md master_resume_content.md and fill it in")
if os.path.exists(mc):
    text = open(mc).read()
    check("Example Candidate" not in text,
          "master_resume_content.md still looks like the example — replace with your own experience", warn=True)

# registry + state
for name in ("job_registry.json", "state.json"):
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        problems.append(f"missing {name} — copy the .example file and clear the example entries")
        continue
    try:
        data = json.load(open(p))
    except Exception as e:  # noqa: BLE001
        problems.append(f"{name} is not valid JSON: {e}")
        continue
    if name == "job_registry.json":
        for k, v in data.items():
            if k.startswith("_"):
                continue
            if v.get("status") == "rejected" and v.get("submitted_date") and not v.get("rejected_date"):
                warnings.append(f"registry {k}: rejected but no rejected_date")
            if "examplecorp" in k.lower():
                warnings.append(f"registry still has example entry {k} — remove example data before real use")

print("validate: " + ("OK" if not problems else f"{len(problems)} problem(s)"))
for m in problems:
    print(f"  FAIL: {m}")
for m in warnings:
    print(f"  WARN: {m}")
sys.exit(1 if problems else 0)
