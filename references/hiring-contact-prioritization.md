# Hiring Contact Prioritization

Use this when building the `Hiring Manager & Recruiter (LinkedIn)` section.

## Contact Selection Logic

1. Prefer explicitly named vacancy owner or hiring manager.
2. If missing, prioritize recruiter explicitly tied to the vacancy/company post.
3. Next, include recruiter/talent partner from the same business unit or geography.
4. Then include likely functional decision stakeholder (for example, Head/Director in the target domain).

## Confidence Labels

- `high`: direct evidence in vacancy page or company hiring post.
- `medium`: role/team match inferred from multiple company signals.
- `low`: broad organizational relevance only.

## Outreach Priority Rule

Always output:

- `Write first`: highest-confidence recruiter or named owner with direct vacancy link.
- `Write second`: next-best recruiter/talent contact with role/geography alignment.
- `Write third`: likely decision stakeholder for escalation/context.

## LinkedIn Connect Note Requirement

In visualization/report output, include:

- `LinkedIn Connect Note (<=200 chars, Write first)`:
  - maximum 200 characters,
  - role + company mention,
  - one concise value-fit phrase,
  - natural tone (no buzzword stacking).

## Output Template

| Priority | Person | Profile | Why This Order | Confidence |
| --- | --- | --- | --- | --- |
| Write first |  |  |  | high/medium/low |
| Write second |  |  |  | high/medium/low |
| Write third |  |  |  | high/medium/low |

Connect note template:

`Hi <Name>, I’m applying for <Role> at <Company>. I lead <value-fit phrase> and would value connecting to share a brief intro.`
