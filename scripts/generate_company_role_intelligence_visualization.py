#!/usr/bin/env python3
"""Generate a rich company-role intelligence visualization from research notes."""

from __future__ import annotations

import argparse
import html
import re
from datetime import datetime, timezone
from pathlib import Path
import sys


def read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def extract_section(text: str, heading: str) -> str:
    pattern = rf"(?ms)^##\s+{re.escape(heading)}\s*\n(.*?)(?=^##\s+|\Z)"
    m = re.search(pattern, text)
    return m.group(1).strip() if m else ""


def extract_section_prefix(text: str, heading_prefix: str) -> str:
    pattern = rf"(?ms)^##\s+{re.escape(heading_prefix)}[^\n]*\n(.*?)(?=^##\s+|\Z)"
    matches = list(re.finditer(pattern, text))
    if not matches:
        return ""
    # Prefer the latest matching section in case notes contain draft duplicates.
    return matches[-1].group(1).strip()


def bullet_lines(block: str) -> list[str]:
    lines: list[str] = []
    for raw in block.splitlines():
        line = raw.strip()
        if line.startswith("- "):
            lines.append(line[2:].strip())
    return lines


def extract_connect_note(text: str) -> str:
    m = re.search(
        r"(?ms)^LinkedIn Connect Note.*?:\s*\n\s*(.+?)(?:\n\n|\Z)",
        text,
    )
    return m.group(1).strip() if m else ""


def extract_markdown_table_rows(block: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in block.splitlines():
        row = line.strip()
        if not row.startswith("|"):
            continue
        if re.match(r"^\|\s*-+\s*\|", row):
            continue
        cells = [c.strip() for c in row.strip("|").split("|")]
        rows.append(cells)
    return rows


def parse_contacts_rows(block: str) -> list[list[str]]:
    rows = extract_markdown_table_rows(block)
    if not rows:
        return []
    # Drop header row if present.
    if rows and rows[0] and rows[0][0].lower() == "priority":
        rows = rows[1:]
    return [r for r in rows if len(r) >= 5]


def parse_sources_from_claims(block: str) -> list[str]:
    rows = extract_markdown_table_rows(block)
    urls: list[str] = []
    for r in rows[1:]:
        if len(r) < 2:
            continue
        url = r[1]
        if url and url not in urls:
            urls.append(url)
    return urls


def parse_news_items(block: str) -> list[dict[str, str]]:
    """Parse bullet-style news notes into readable items with links."""
    items: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    current_meta = ""
    for raw in block.splitlines():
        m = re.match(r"^(\s*)-\s+(.*)$", raw.rstrip())
        if not m:
            continue
        indent, text = m.group(1), m.group(2).strip()
        if not text:
            continue
        if text.startswith("http://") or text.startswith("https://"):
            if current is None:
                current = {"title": text, "url": text, "meta": current_meta}
                items.append(current)
            elif not current.get("url"):
                current["url"] = text
            continue

        low = text.lower()
        # Top-level headings organize the news section; keep as meta, not as news cards.
        if len(indent) == 0 and text.endswith(":"):
            if low.startswith("evidence source"):
                current_meta = ""
            else:
                current_meta = text.rstrip(":")
            continue

        # Skip structural evidence-only notes.
        if low.startswith("evidence source"):
            continue

        if not current_meta and ("payload" in low or "accessed" in low):
            continue

        inline_url = re.search(r"https?://\S+", text)
        title = text
        url = ""
        if inline_url:
            url = inline_url.group(0).rstrip(").,")
            title = text.replace(inline_url.group(0), "").strip(" ;,-")

        current = {"title": title or text, "url": url, "meta": current_meta}
        items.append(current)
    return items


def parse_independent_news_table(block: str) -> list[dict[str, str]]:
    rows = extract_markdown_table_rows(block)
    if rows and rows[0] and rows[0][0].lower() == "date":
        rows = rows[1:]
    out: list[dict[str, str]] = []
    for r in rows:
        if len(r) < 4:
            continue
        out.append({"title": r[3], "url": r[2], "meta": f"{r[0]} · {r[1]}"})
    return out


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def format_pretty_date(raw: str) -> str:
    try:
        dt = datetime.fromisoformat(raw).astimezone(timezone.utc)
        return dt.strftime("%B %-d, %Y")
    except Exception:
        return raw


def build_html(
    *,
    company: str,
    role: str,
    vacancy_url: str,
    generated_on: str,
    top_role_signals: list[str],
    latest_news: list[dict[str, str]],
    mission_values_goals: list[str],
    strong_fit: list[str],
    contacts: list[list[str]],
    connect_note: str,
    sources: list[str],
) -> str:
    chips = "".join(f'<span class="chip">{esc(x)}</span>' for x in top_role_signals[:3])
    top_signals_list = "".join(f"<li>{esc(x)}</li>" for x in top_role_signals[:6])
    news_cards = ""
    for item in latest_news[:8]:
        title = item.get("title", "")
        url = item.get("url", "")
        meta = item.get("meta", "")
        link_html = f'<a href="{esc(url)}">Open source</a>' if url else ""
        meta_html = f'<p class="news-meta">{esc(meta)}</p>' if meta else ""
        news_cards += (
            '<div class="news-item">'
            f'<p class="news-title">{esc(title)}</p>'
            f"{meta_html}"
            f'{f"<p>{link_html}</p>" if link_html else ""}'
            "</div>"
        )
    if not news_cards:
        news_cards = ""
    mvg_list = "".join(f"<li>{esc(x)}</li>" for x in mission_values_goals[:6]) or "<li>Add mission/values/goals signals.</li>"
    fit_list = "".join(
        f'<div class="fit-item"><h3>Fit Signal</h3><p>{esc(x)}</p></div>' for x in strong_fit[:6]
    )
    sources_links = " • ".join(f'<a href="{esc(u)}">{esc(u)}</a>' for u in sources[:10])

    contact_rows = ""
    if contacts:
        for row in contacts[:5]:
            priority, person, profile, reason, confidence = row[:5]
            confidence_class = "conf-high" if confidence.lower().startswith("high") else "conf-med"
            first_class = " first" if "write first" in priority.lower() else ""
            contact_rows += (
                "<tr>"
                f'<td><span class="priority{first_class}">{esc(priority)}</span></td>'
                f"<td>{esc(person)}</td>"
                f'<td><a href="{esc(profile)}">{esc(profile)}</a></td>'
                f'<td><span class="{confidence_class}">{esc(confidence)}</span></td>'
                f"<td>{esc(reason)}</td>"
                "</tr>"
            )
    else:
        contact_rows = (
            "<tr><td><span class='priority'>N/A</span></td><td>N/A</td><td>N/A</td>"
            "<td><span class='conf-med'>medium</span></td><td>Add hiring contact rows in notes.</td></tr>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(company)} {esc(role)} - Intelligence Report</title>
  <style>
    :root {{
      --bg0: #0d1220; --bg1: #111a2e; --card: #f8fbff; --ink: #0f172a; --muted: #334155;
      --line: #dbe4f2; --good: #166534; --warn: #9a3412;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: "Avenir Next", "Segoe UI", sans-serif; color: var(--ink);
      background: radial-gradient(1000px 450px at 10% -10%, #20375f 0%, transparent 65%),
      radial-gradient(900px 380px at 95% 0%, #1a4853 0%, transparent 65%), linear-gradient(165deg, var(--bg0), var(--bg1)); }}
    .wrap {{ max-width: 1140px; margin: 28px auto; padding: 0 16px; }}
    .hero {{ border: 1px solid #2a3d62; border-radius: 18px; padding: 26px 22px;
      background: linear-gradient(120deg, rgba(12, 20, 34, 0.88), rgba(19, 37, 64, 0.74)); color: #e2e8f0; margin-bottom: 14px; }}
    h1 {{ margin: 0 0 8px; line-height: 1.08; font-size: clamp(28px, 4vw, 44px); }}
    .sub {{ margin: 0; color: #cbd5e1; font-size: 14px; }}
    .grid {{ display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 12px; }}
    .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 16px; box-shadow: 0 8px 22px rgba(2, 6, 23, .12); }}
    .s12 {{ grid-column: span 12; }} .s8 {{ grid-column: span 8; }} .s6 {{ grid-column: span 6; }} .s4 {{ grid-column: span 4; }}
    h2 {{ margin: 0 0 10px; font-size: 20px; }} h3 {{ margin: 0 0 6px; font-size: 14px; color: #1e3a8a; }}
    p {{ margin: 8px 0; color: var(--muted); }} ul {{ margin: 0; padding-left: 18px; }} li {{ margin: 6px 0; color: var(--muted); }}
    a {{ color: #0369a1; text-decoration-thickness: 1.5px; }}
    .chip {{ display: inline-block; background: #eef2ff; color: #1e3a8a; border: 1px solid #c7d2fe; border-radius: 999px; padding: 4px 10px; margin: 0 8px 8px 0; font-size: 12px; }}
    .team-table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    .team-table th, .team-table td {{ text-align: left; vertical-align: top; border-bottom: 1px solid #e2e8f0; padding: 9px 8px; color: var(--muted); }}
    .team-table th {{ color: #0f172a; background: #f1f5f9; }}
    .conf-high {{ color: #166534; font-weight: 700; }} .conf-med {{ color: #9a3412; font-weight: 700; }}
    .priority {{ display: inline-block; border-radius: 999px; padding: 2px 9px; font-size: 11px; font-weight: 700; border: 1px solid #cbd5e1; background: #f8fafc; color: #0f172a; white-space: nowrap; }}
    .first {{ border-color: #86efac; background: #dcfce7; color: #166534; }}
    .fit-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
    .fit-item {{ border: 1px solid #dbe5f4; background: #f8fbff; border-radius: 12px; padding: 12px; }}
    .news-list {{ display: grid; gap: 10px; }}
    .news-item {{ border: 1px solid #dbe5f4; background: #f8fbff; border-radius: 12px; padding: 12px; }}
    .news-title {{ margin: 0; color: #0f172a; font-weight: 600; }}
    .news-meta {{ margin: 6px 0 0; color: #64748b; font-size: 13px; }}
    @media (max-width: 920px) {{ .s8, .s6, .s4 {{ grid-column: span 12; }} .fit-grid {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <h1>{esc(company)} {esc(role)}<br/>Company & Role Intelligence</h1>
      <p class="sub">Generated on {esc(generated_on)} • Vacancy: <a href="{esc(vacancy_url)}">{esc(vacancy_url)}</a></p>
    </section>
    <section class="grid">
      <article class="card s8"><h2>Executive Summary</h2><p>Targeted role research synthesized from vacancy, company signals, and candidate evidence.</p>{chips}</article>
      <article class="card s4"><h2>Role Pulse</h2><p>Use this view to align outreach and letter messaging to what matters most now.</p></article>
      <article class="card s6"><h2>Top Role Signals</h2><ul>{top_signals_list}</ul></article>
      <article class="card s6"><h2>Latest And Most Important News</h2><div class="news-list">{news_cards}</div></article>
      <article class="card s12"><h2>Mission, Values, Goals</h2><ul>{mvg_list}</ul></article>
      <article class="card s12">
        <h2>Hiring Manager & Recruiter (LinkedIn)</h2>
        <table class="team-table">
          <thead><tr><th>Priority</th><th>Person</th><th>Profile</th><th>Confidence</th><th>Why This Order</th></tr></thead>
          <tbody>{contact_rows}</tbody>
        </table>
      </article>
      <article class="card s12"><h2>LinkedIn Connect Note (<=200 chars, Write first)</h2><p>{esc(connect_note or "Add connect note in research notes.")}</p></article>
      <article class="card s12"><h2>Why I Am a Strong Fit for This Role</h2><div class="fit-grid">{fit_list}</div></article>
      <article class="card s12"><h2>Sources</h2><p>{sources_links}</p></article>
    </section>
  </div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate company-role intelligence visualization HTML")
    parser.add_argument("--company", required=True)
    parser.add_argument("--role", required=True)
    parser.add_argument("--vacancy-url", required=True)
    parser.add_argument("--research-notes", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--generated-on", default=datetime.now(timezone.utc).strftime("%B %d, %Y"))
    args = parser.parse_args()

    notes = read_text(args.research_notes)
    vacancy_signals = bullet_lines(extract_section(notes, "Vacancy Signals"))
    latest_news = parse_news_items(extract_section_prefix(notes, "Latest And Most Important Company News"))
    if not latest_news:
        latest_news = parse_independent_news_table(extract_section(notes, "Independent News"))
    mvg = bullet_lines(extract_section(notes, "Mission/Values/Goals"))
    fit = bullet_lines(extract_section(notes, "Why I Am a Strong Fit for This Role"))
    contacts_rows = parse_contacts_rows(extract_section(notes, "Hiring Manager & Recruiter (LinkedIn)"))
    connect_note = extract_connect_note(notes)
    sources = parse_sources_from_claims(extract_section(notes, "Claims Used In Letter"))

    missing: list[str] = []
    if not vacancy_signals:
        missing.append("Vacancy Signals")
    if not latest_news:
        missing.append("Latest And Most Important Company News (or Independent News)")
    if not fit:
        missing.append("Why I Am a Strong Fit for This Role")
    if not sources:
        missing.append("Claims Used In Letter (source URLs)")
    if missing:
        print(
            "error: cannot generate non-empty visualization; missing required sections: "
            + ", ".join(missing),
            file=sys.stderr,
        )
        return 2

    html_out = build_html(
        company=args.company,
        role=args.role,
        vacancy_url=args.vacancy_url,
        generated_on=format_pretty_date(args.generated_on),
        top_role_signals=vacancy_signals,
        latest_news=latest_news,
        mission_values_goals=mvg,
        strong_fit=fit,
        contacts=contacts_rows,
        connect_note=connect_note,
        sources=sources,
    )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
    if out_path.stat().st_size < 2500:
        print("error: generated visualization is unexpectedly small", file=sys.stderr)
        return 3
    print(str(out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
