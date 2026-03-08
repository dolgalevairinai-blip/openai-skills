---
name: post-adapt-cover-letter-research
description: Research the target company and role after CV adaptation, then produce a source-backed cover letter draft for the same vacancy. Use when you have an adapted CV, a vacancy URL, and need current signals from official sources, LinkedIn, and recent news.
---

# Post Adapt Cover Letter Research

## Overview

Use this skill after CV tailoring is complete. It extracts role and company signals, maps them to candidate evidence from the adapted CV, and outputs a targeted cover letter draft with verifiable claims.

## Required Inputs

- Adapted CV path (`.docx`).
- Vacancy link (required).
- Optional constraints: letter length, tone, must-mention points, excluded topics.

If the vacancy link is missing, stop and request it.

## Setup

- Python 3.10+.
- Install dependencies:
  - `python3 -m pip install -r requirements.txt`

## Workflow

1. Initialize workspace
- Run:
  - `python3 scripts/init_cover_letter_workspace.py --vacancy-url "<url>" --company "<company>" --role "<role>" --base-dir tmp/cover-letter-research`
- This creates deterministic files for notes, alignment map, draft, and visualization.

2. Extract vacancy signals
- Extract role title, team scope, responsibilities, required skills, and preferred skills from the vacancy URL.
- If needed, reuse:
  - `python3 ../adapt-cv-docx/scripts/extract_vacancy_from_url.py --url "<url>" --out tmp/cover-letter-research/vacancy-clean.txt`
- Save extracted requirements into `research-notes.md`.

3. Run company research (current information required)
- Use primary sources first:
  - Company website: About, Product/Solutions, Careers, Press/Newsroom, Blog.
  - Company LinkedIn page and recent posts.
- Then add independent sources:
  - Recent news coverage (prioritize last 12 months).
  - Optional: interviews/podcasts from executives.
- For each claim used in the letter, record at least one source URL and publication date.

4. Identify hiring contacts (LinkedIn-first)
- Build a `Hiring Contacts` block in `research-notes.md` with:
  - Hiring manager (if explicitly available),
  - Recruiter(s),
  - Likely decision stakeholders.
- If the exact hiring manager is not publicly identifiable:
  - infer the most likely contacts from recruiter mentions, team/job-family leaders, and adjacent leadership roles.
  - mark each contact with confidence (`high`, `medium`, `low`) and evidence note.
- Rank contacts by outreach priority and include:
  - `Write first: <name + profile link + reason>`
  - `Write second: ...`
  - `Write third: ...`

5. Extract mission, values, and strategic goals
- Build a `Mission/Values/Goals` section in `research-notes.md` with:
  - Mission/positioning signals.
  - Values/culture signals.
  - Near-term business goals inferred from official announcements and hiring pattern.
- Assign a confidence marker to each signal:
  - `explicit` (directly stated),
  - `inferred` (supported by multiple sources).

6. Build relevance map
- Use `alignment-map.md` and map:
  - Job requirement -> Evidence from adapted CV -> Company/context signal -> Letter talking point.
- Remove claims that are not supported by CV evidence or reliable sources.

7. Draft the cover letter
- Follow structure in [references/cover-letter-structure.md](references/cover-letter-structure.md).
- Apply rules in [references/cover-letter-best-practices-2026.md](references/cover-letter-best-practices-2026.md).
- Keep claims factual and specific.
- Use exact role/company naming from the vacancy.
- Keep tone concise, specific, and business-relevant.
- Intro must be CV-anchored, not generic:
  - first paragraph must include at least one explicit CV anchor (current role, years of experience, or quantified relevant outcome),
  - then connect that evidence to company/role motivation.
- Ensure at least one sentence aligns candidate approach to company mission/values (without generic flattery).
- Include one sentence that references the latest and most important company news that is relevant to the role.
- Final cover letter output format must be `.docx`.

8. Build visualization output (required)
- Generate the HTML visualization with:
  - `python3 scripts/generate_company_role_intelligence_visualization.py --company "<company>" --role "<role>" --vacancy-url "<url>" --research-notes "tmp/cover-letter-research/<slug>/research-notes.md" --out "output/cover-letter/<slug>-company-role-intelligence-YYYY-MM-DD.html"`
- The visualization must match the rich "Company & Role Intelligence" layout pattern and summarize:
  - Vacancy signals
  - Latest and most important company news in a readable card/list layout (not raw bullets)
  - Clickable links for each news item used in recommendations
  - Hiring Manager & Recruiter (LinkedIn) outreach priorities
  - Mission/Values/Goals recommendations
  - Why I Am a Strong Fit for This Role
- Save to `output/cover-letter/<slug>-company-role-intelligence-YYYY-MM-DD.html`.

9. Quality gate before delivery
- Verify every external claim has a source in `research-notes.md`.
- Verify no fabricated facts, tools, dates, achievements, or company details.
- Verify the letter ties candidate evidence to current company priorities.
- Verify the letter references latest and most important company news (relevant to role).
- Verify the report includes a `Hiring Manager & Recruiter (LinkedIn)` section.
- Verify it contains:
  - explicitly named contacts when available,
  - most likely contacts when exact owner is unavailable,
  - outreach priority order with `Write first` clearly highlighted.
- Verify visualization/report includes a LinkedIn connection note block:
  - `LinkedIn Connect Note (<=200 chars, Write first)`.
- Verify recommendations include:
  - one mission-fit angle,
  - one values-fit angle,
  - one goals-fit angle.
- Verify the report includes a dedicated section titled:
  - `Why I Am a Strong Fit for This Role`
- Ensure this section contains 4 to 6 evidence-based bullets linking:
  - candidate strengths,
  - role requirements,
  - company mission/values/goals context.
- Visualization must be non-empty:
  - generator command must succeed (non-zero exit means missing required content),
  - resulting HTML must contain real populated sections (no placeholders),
  - file size should be materially populated (not a stub/blank export).
- Cover letter must be non-empty and final-quality:
  - run `python3 scripts/validate_cover_letter_docx.py --docx "output/cover-letter/<slug>-cover-letter.docx"`,
  - command must succeed,
  - first paragraph must pass CV-anchor check,
  - no placeholder/template text is allowed in final `.docx`.
- If information is stale or contradictory, state uncertainty in notes and avoid over-claiming in the letter.
- Run smoke test before shipping skill updates:
  - `python3 scripts/smoke_test.py --skill-dir /absolute/path/to/post-adapt-cover-letter-research`

## Output Contract

Final outputs must include only:
- `output/cover-letter/<slug>-cover-letter.docx`
- `output/cover-letter/<slug>-company-role-intelligence-YYYY-MM-DD.html`

Internal working artifacts (for processing only, do not report as final outputs):
- `tmp/cover-letter-research/<slug>/research-notes.md`
- `tmp/cover-letter-research/<slug>/alignment-map.md`

Quality expectations for the two final outputs:
- Cover letter uses source-backed claims and includes latest/most important company news relevance.
- Visualization includes citations, mission/values/goals recommendations, ranked outreach priorities (`Write first`, `Write second`, `Write third`), connect note, and `Why I Am a Strong Fit for This Role`.

## Research Rules

- Prefer primary sources over commentary.
- Prioritize recency; explicitly label dates in notes.
- Do not quote large blocks; summarize with attribution.
- Do not include sensitive or unverified information.

## Scripts

- `scripts/init_cover_letter_workspace.py`
  - Initialize deterministic workspace files and output paths.
- `scripts/generate_company_role_intelligence_visualization.py`
  - Generate rich company-specific `Company & Role Intelligence` HTML from `research-notes.md`.
- `scripts/smoke_test.py`
  - Validate init + visualization generation end-to-end.
- `scripts/validate_cover_letter_docx.py`
  - Validate that the final cover letter `.docx` is populated and not a template stub.

## References

- [references/research-checklist.md](references/research-checklist.md)
- [references/cover-letter-structure.md](references/cover-letter-structure.md)
- [references/cover-letter-best-practices-2026.md](references/cover-letter-best-practices-2026.md)
- [references/company-mission-values-goals.md](references/company-mission-values-goals.md)
- [references/hiring-contact-prioritization.md](references/hiring-contact-prioritization.md)
