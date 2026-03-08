#!/usr/bin/env python3
"""Initialize deterministic workspace files for cover-letter research."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict

from docx import Document


DEFAULT_BASE_DIR = "tmp/cover-letter-research"
OUTPUT_DIR = Path("output/cover-letter")


class Artifacts(TypedDict):
    research_notes: str
    alignment_map: str
    cover_letter_draft: str
    visualization: str


class Manifest(TypedDict):
    created_utc: str
    company: str
    role: str
    vacancy_url: str
    slug: str
    artifacts: Artifacts


def slugify(value: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return re.sub(r"-{2,}", "-", text) or "item"


def write_if_missing(path: Path, content: str) -> None:
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Initialize cover-letter research workspace")
    parser.add_argument("--company", required=True, help="Company name")
    parser.add_argument("--role", required=True, help="Role title")
    parser.add_argument("--vacancy-url", required=True, help="Vacancy URL")
    parser.add_argument(
        "--base-dir",
        default=DEFAULT_BASE_DIR,
        help="Base directory for research artifacts",
    )
    return parser


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def today_utc_date() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def build_slug(company: str, role: str) -> str:
    return f"{slugify(company)}-{slugify(role)}"


def research_notes_template(company: str, role: str, vacancy_url: str, created_utc: str) -> str:
    return f"""# Research Notes: {company} - {role}

- Created (UTC): {created_utc}
- Vacancy URL: {vacancy_url}

## Vacancy Signals

- Role title:
- Team/function:
- Core responsibilities:
- Must-have requirements:
- Preferred requirements:

## Company Website Findings

- About:
- Product/Solutions:
- Careers/Values:
- Press/Newsroom:
- Blog/Resources:

## LinkedIn Findings

- Company page:
- Relevant leaders/posts:
- Hiring or growth signals:

## Independent News

| Date | Source | URL | Relevance |
| --- | --- | --- | --- |
| YYYY-MM-DD |  |  |  |

## Claims Used In Letter

| Claim | Source URL | Publication Date |
| --- | --- | --- |
|  |  |  |
"""


def alignment_map_template() -> str:
    return """# Alignment Map

| Job Requirement | CV Evidence | Company/Market Context | Letter Talking Point |
| --- | --- | --- | --- |
|  |  |  |  |
"""


def write_cover_letter_docx_template(path: Path, company: str, role: str) -> None:
    if path.exists():
        return
    doc = Document()
    doc.add_heading(f"Cover Letter Draft: {company} - {role}", level=1)
    doc.add_paragraph("Dear Hiring Team,")
    doc.add_paragraph("[Paragraph 1: Role + why this company now]")
    doc.add_paragraph("[Paragraph 2: Most relevant evidence from adapted CV]")
    doc.add_paragraph("[Paragraph 3: Fit and contribution in this specific role]")
    doc.add_paragraph("Thank you for your time and consideration.")
    doc.save(str(path))


def visualization_template(company: str, role: str) -> str:
    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>Cover Letter Research Visualization - {company} - {role}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 24px; line-height: 1.5; color: #1f2937; }}
    h1, h2 {{ margin: 0 0 10px; }}
    section {{ margin: 18px 0; padding: 14px; border: 1px solid #e5e7eb; border-radius: 10px; }}
    ul {{ margin: 8px 0 0 20px; }}
    .muted {{ color: #6b7280; }}
  </style>
</head>
<body>
  <h1>Cover Letter Research Visualization</h1>
  <p class=\"muted\">Company: {company} | Role: {role}</p>
  <section>
    <h2>Vacancy Signals</h2>
    <ul><li>Populate from research-notes.md</li></ul>
  </section>
  <section>
    <h2>Latest And Most Important News</h2>
    <ul><li>Add dated links and role relevance.</li></ul>
  </section>
  <section>
    <h2>Hiring Manager & Recruiter (LinkedIn)</h2>
    <ul><li>Write first / second / third</li></ul>
  </section>
  <section>
    <h2>Mission / Values / Goals</h2>
    <ul><li>Add one recommendation for each.</li></ul>
  </section>
  <section>
    <h2>Why I Am a Strong Fit for This Role</h2>
    <ul><li>Add 4-6 evidence-based bullets.</li></ul>
  </section>
</body>
</html>
"""


def build_manifest(
    created_utc: str,
    company: str,
    role: str,
    vacancy_url: str,
    slug: str,
    artifacts: Artifacts,
) -> Manifest:
    return {
        "created_utc": created_utc,
        "company": company,
        "role": role,
        "vacancy_url": vacancy_url,
        "slug": slug,
        "artifacts": artifacts,
    }


def initialize_workspace(company: str, role: str, vacancy_url: str, base_dir: str) -> Manifest:
    slug = build_slug(company, role)
    created_utc = now_utc_iso()

    root = Path(base_dir) / slug
    root.mkdir(parents=True, exist_ok=True)

    notes_path = root / "research-notes.md"
    write_if_missing(
        notes_path,
        research_notes_template(
            company=company,
            role=role,
            vacancy_url=vacancy_url,
            created_utc=created_utc,
        ),
    )

    map_path = root / "alignment-map.md"
    write_if_missing(map_path, alignment_map_template())

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    draft_path = OUTPUT_DIR / f"{slug}-cover-letter.docx"
    write_cover_letter_docx_template(draft_path, company=company, role=role)
    viz_path = OUTPUT_DIR / f"{slug}-company-role-intelligence-{today_utc_date()}.html"
    write_if_missing(viz_path, visualization_template(company=company, role=role))

    manifest = build_manifest(
        created_utc=created_utc,
        company=company,
        role=role,
        vacancy_url=vacancy_url,
        slug=slug,
        artifacts={
            "research_notes": str(notes_path),
            "alignment_map": str(map_path),
            "cover_letter_draft": str(draft_path),
            "visualization": str(viz_path),
        },
    )
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    manifest = initialize_workspace(
        company=args.company,
        role=args.role,
        vacancy_url=args.vacancy_url,
        base_dir=args.base_dir,
    )

    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
