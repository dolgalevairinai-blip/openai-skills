#!/usr/bin/env python3
"""Validate that a cover-letter DOCX is materially populated (not a template stub)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document


PLACEHOLDER_PATTERNS = [
    re.compile(r"\[Paragraph\s+\d+:", re.IGNORECASE),
    re.compile(r"\[.*\]"),
]


def has_placeholder(text: str) -> bool:
    low = text.lower()
    if "cover letter draft:" in low:
        return True
    return any(p.search(text) for p in PLACEHOLDER_PATTERNS)


def has_cv_anchor_intro(first_body_paragraph: str) -> bool:
    patterns = [
        re.compile(r"\bin my current role\b", re.IGNORECASE),
        re.compile(r"\bwith\s+\d+\+?\s+years?\b", re.IGNORECASE),
        re.compile(r"\bas\s+(an?|the)\s+[^,.]{2,50}\s+at\s+[^,.]{2,60}\b", re.IGNORECASE),
        re.compile(r"[$€£]\s?\d"),
    ]
    return any(p.search(first_body_paragraph) for p in patterns)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate cover-letter .docx content quality")
    parser.add_argument("--docx", required=True, help="Path to cover-letter .docx")
    parser.add_argument("--min-chars", type=int, default=700, help="Minimum non-whitespace characters")
    parser.add_argument("--min-paragraphs", type=int, default=4, help="Minimum non-empty paragraphs")
    args = parser.parse_args()

    path = Path(args.docx)
    if not path.exists():
        print("error: cover-letter file does not exist", file=sys.stderr)
        return 2
    if path.suffix.lower() != ".docx":
        print("error: cover-letter output must be .docx", file=sys.stderr)
        return 2

    doc = Document(str(path))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    joined = "\n".join(paragraphs)
    non_ws_len = len(re.sub(r"\s+", "", joined))

    if len(paragraphs) < args.min_paragraphs:
        print(f"error: cover letter too short: only {len(paragraphs)} non-empty paragraphs", file=sys.stderr)
        return 3
    if non_ws_len < args.min_chars:
        print(
            f"error: cover letter too short: {non_ws_len} non-whitespace chars (< {args.min_chars})",
            file=sys.stderr,
        )
        return 3
    if has_placeholder(joined):
        print("error: cover letter contains placeholder/template text", file=sys.stderr)
        return 3

    # Intro must be evidence-anchored to candidate CV context.
    body_paragraphs = paragraphs[:]
    if body_paragraphs and body_paragraphs[0].lower().startswith("dear "):
        body_paragraphs = body_paragraphs[1:]
    if not body_paragraphs:
        print("error: cover letter body is empty", file=sys.stderr)
        return 3
    if not has_cv_anchor_intro(body_paragraphs[0]):
        print(
            "error: intro paragraph is not CV-anchored (add current role, years, or quantified evidence)",
            file=sys.stderr,
        )
        return 3

    print(str(path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
