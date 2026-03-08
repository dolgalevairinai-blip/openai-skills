#!/usr/bin/env python3
"""Smoke test for post-adapt-cover-letter-research skill scripts."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise SystemExit(proc.returncode)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run smoke test for cover-letter skill")
    parser.add_argument("--skill-dir", required=True, help="Path to post-adapt-cover-letter-research skill dir")
    parser.add_argument("--tmp-dir", default="/tmp/cover-letter-skill-smoke", help="Temp output dir")
    args = parser.parse_args()

    skill_dir = Path(args.skill_dir)
    scripts_dir = skill_dir / "scripts"

    run(
        [
            "python3",
            str(scripts_dir / "init_cover_letter_workspace.py"),
            "--vacancy-url",
            "https://example.com/role",
            "--company",
            "SmokeCo",
            "--role",
            "AI PM",
            "--base-dir",
            args.tmp_dir,
        ]
    )

    notes_path = Path(args.tmp_dir) / "smokeco-ai-pm" / "research-notes.md"
    notes_path.write_text(
        """# Research Notes: SmokeCo - AI PM

## Vacancy Signals
- Own roadmap
- Lead cross-functional team

## Latest And Most Important Company News (As Of 2026-03-08)
- Latest official newsroom items (dated 2026-03-01):
  - Product launch across new market
    - https://example.com/news/product-launch
- Most important product signal:
  - Platform reliability milestone
    - https://example.com/news/reliability

## Hiring Manager & Recruiter (LinkedIn)
| Priority | Person | Profile | Why This Order | Confidence |
| --- | --- | --- | --- | --- |
| Write first | Alex Doe | https://linkedin.com/in/alex | Direct recruiter signal | high |

LinkedIn Connect Note (<=200 chars, Write first):
Hi Alex, I’m applying for AI PM and would value connecting.

## Mission/Values/Goals
- Mission: Ship reliable products

## Why I Am a Strong Fit for This Role
- I shipped roadmap outcomes with measurable metrics.

## Claims Used In Letter
| Claim | Source URL | Publication Date |
| --- | --- | --- |
| Product launch | https://example.com/news/product-launch | 2026-03-01 |
""",
        encoding="utf-8",
    )

    out = Path(args.tmp_dir) / "smokeco-ai-pm-intelligence.html"
    run(
        [
            "python3",
            str(scripts_dir / "generate_company_role_intelligence_visualization.py"),
            "--company",
            "SmokeCo",
            "--role",
            "AI PM",
            "--vacancy-url",
            "https://example.com/role",
            "--research-notes",
            str(notes_path),
            "--out",
            str(out),
        ]
    )

    html = out.read_text(encoding="utf-8")
    required = [
        "Company & Role Intelligence",
        "Latest And Most Important News",
        "Open source",
        "Write first",
        "Why I Am a Strong Fit for This Role",
    ]
    missing = [x for x in required if x not in html]
    if missing:
        raise SystemExit(f"smoke test failed, missing markers: {missing}")
    if "Add latest company news" in html or "No sources captured" in html:
        raise SystemExit("smoke test failed, visualization contains placeholder content")
    if out.stat().st_size < 2500:
        raise SystemExit("smoke test failed, visualization too small")

    # Validate non-empty cover-letter docx requirement on a populated sample.
    cover_docx = Path("output/cover-letter/smokeco-ai-pm-cover-letter.docx")
    from docx import Document  # local import to keep startup fast

    d = Document()
    d.add_paragraph("Dear Hiring Team,")
    d.add_paragraph(
        "In my current role as Analytics Lead at SmokeCo with 8+ years of experience, I am applying for the AI PM role and focus on shipping roadmap outcomes with measured business impact."
    )
    d.add_paragraph(
        "I have led cross-functional delivery across Product, Engineering, and Data with quantified operational gains and clear decision documentation."
    )
    d.add_paragraph(
        "I would value the opportunity to contribute this approach to SmokeCo's current product priorities and growth goals."
    )
    d.add_paragraph("Thank you for your time and consideration.")
    d.save(str(cover_docx))

    run(
        [
            "python3",
            str(scripts_dir / "validate_cover_letter_docx.py"),
            "--docx",
            str(cover_docx),
            "--min-chars",
            "220",
        ]
    )

    print("smoke test passed")
    print(str(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
