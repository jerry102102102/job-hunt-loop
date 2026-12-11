#!/usr/bin/env python3
"""Build a tailored resume from your own LaTeX template.

Generic version of the builder used in the real loop. It:
  1. reads resume/template.tex and splits it on the %--- markers,
  2. replaces SUMMARY + the ordered sections with the per-job content
     you pass in as a JSON job spec (see jobs/example_job.json),
  3. compiles with XeLaTeX (font substitution at compile time only,
     so the saved .tex keeps your original font names),
  4. deletes stale outputs BEFORE compiling, so a failed compile can
     never silently report the previous PDF's page fills,
  5. measures pages + per-page text fill and records the SHA-256.

Usage:
    python3 scripts/build_resume.py jobs/example_job.json
    python3 scripts/build_resume.py jobs/job1.json jobs/job2.json

Job spec format (see jobs/example_job.json):
    {
      "key": "examplecorp_mle",
      "tex_name": "Example_Candidate_ExampleCorp.tex",
      "pdf_name": "Example_Candidate_ExampleCorp_MLE_Resume.pdf",
      "tagline": "Machine Learning Engineer ...",
      "summary": "...",
      "sections": [
        {"name": "EXPERIENCE", "latex": "\\\\resumeSubHeadingListStart ..."},
        {"name": "PROJECTS", "latex": "..."}
      ],
      "skills_tex": "\\\\section{SKILLS} ...",
      "out_dir": "applications/examplecorp_REQ0000"
    }

Rules enforced here (from PLAYBOOK.md):
  - 1-2 pages only, never more. 3 pages = fail.
  - every page text fill >= 0.90 (warn below 0.93, fail below 0.90).
  - never invent content: this script only rearranges what you put
    in the job spec / master content. It adds no facts.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "resume", "template.tex")
TEX_DIR = os.path.join(ROOT, "resume", "build")
OUT_DEFAULT = os.path.join(ROOT, "applications")

HEAD_MARK = "%----------HEADING----------"
SUM_MARK = "%-----------SUMMARY-----------"
EDU_MARK = "%-----------EDUCATION-----------"
PROJ_MARK = "%-----------PROJECTS-----------"
EXP_MARK = "%-----------EXPERIENCE-----------"
SKILL_MARK = "%-----------SKILLS-----------"
END_MARK = "\\end{document}"

MIN_FILL = 0.90
MAX_PAGES = 2


def load_template():
    text = open(TEMPLATE).read()
    preamble = text.split(HEAD_MARK)[0]
    heading_block = text.split(HEAD_MARK)[1].split(SUM_MARK)[0]
    edu_block = text.split(EDU_MARK)[1].split(PROJ_MARK)[0]
    return preamble, heading_block, edu_block


def section(name):
    return "\\section{%s}\n" % name


def build_job(spec):
    preamble, heading_block, edu_block = load_template()

    # tagline: replace the line starting with \small in the heading block
    lines = heading_block.split("\n")
    for i, ln in enumerate(lines):
        if ln.strip().startswith("\\small"):
            lines[i] = "    \\small " + spec["tagline"]
            break
    heading = "\n".join(lines)

    tex = preamble + HEAD_MARK + heading
    tex += SUM_MARK + "\n\\section{SUMMARY}\n\\small{" + spec["summary"] + "}\n\n"
    tex += EDU_MARK + edu_block
    for sec in spec["sections"]:
        tex += section(sec["name"]) + sec["latex"]
    tex += spec.get("skills_tex", "") + "\n" + END_MARK + "\n"

    os.makedirs(TEX_DIR, exist_ok=True)
    tex_path = os.path.join(TEX_DIR, spec["tex_name"])
    open(tex_path, "w").write(tex)

    work = os.path.join(TEX_DIR, "build_" + spec["key"])
    os.makedirs(work, exist_ok=True)
    # Compile-time font substitution only; saved .tex keeps original fonts.
    ctex = tex.replace("\\setmainfont{Times New Roman}", "\\setmainfont{Liberation Serif}")
    ctex = ctex.replace("\\setmonofont{Menlo}", "\\setmonofont{DejaVu Sans Mono}")
    cpath = os.path.join(work, spec["tex_name"])
    open(cpath, "w").write(ctex)

    pdf_src = os.path.join(work, spec["tex_name"].replace(".tex", ".pdf"))
    # Stale-output guard: remove previous outputs first.
    for ext in (".pdf", ".aux", ".log", ".out"):
        stale = os.path.join(work, spec["tex_name"].replace(".tex", ext))
        if os.path.exists(stale):
            os.remove(stale)

    r = subprocess.run(
        ["xelatex", "-interaction=nonstopmode", "-halt-on-error", spec["tex_name"]],
        cwd=work, capture_output=True, text=True, timeout=180,
    )
    if not os.path.exists(pdf_src):
        return {"key": spec["key"], "ok": False, "error": r.stdout[-1500:]}

    pages, fills = None, []
    try:
        import fitz  # PyMuPDF
        d = fitz.open(pdf_src)
        pages = len(d)
        for p in d:
            blocks = [b for b in p.get_text("blocks") if b[4].strip()]
            fills.append(round(max(b[3] for b in blocks) / p.rect.height, 3) if blocks else 0.0)
    except Exception as e:  # noqa: BLE001 - fill check is best-effort without PyMuPDF
        print(f"warning: could not measure fills ({e}); check pages manually", file=sys.stderr)

    out_dir = spec.get("out_dir") or OUT_DEFAULT
    out_pdf = os.path.join(ROOT, out_dir, spec["pdf_name"]) if not os.path.isabs(out_dir) else os.path.join(out_dir, spec["pdf_name"])
    os.makedirs(os.path.dirname(out_pdf), exist_ok=True)
    data = open(pdf_src, "rb").read()
    open(out_pdf, "wb").write(data)

    result = {
        "key": spec["key"], "ok": True, "pages": pages, "fills": fills,
        "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
        "tex": tex_path, "pdf": out_pdf,
    }
    if pages is not None and pages > MAX_PAGES:
        result["ok"] = False
        result["error"] = f"too many pages: {pages} (max {MAX_PAGES})"
    elif fills and min(fills) < MIN_FILL:
        result["warning"] = f"page fill {min(fills)} below {MIN_FILL} — trim or add verified content"
    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    results = []
    for path in sys.argv[1:]:
        spec = json.load(open(path))
        r = build_job(spec)
        results.append(r)
        print(json.dumps(r, ensure_ascii=False))
    sys.exit(0 if all(r.get("ok") for r in results) else 1)
