"""Relationship recency and "everything about X" lookups over the wiki."""
from datetime import date
from pathlib import Path

from .vault import DATE_RE, INDEX, LOG, WIKI, frontmatter, links, note_date, notes, parse_date, sensitivity


def last_contact(root: Path) -> dict:
    """person page stem -> most recent date: max(page's `last_contact:`, dated notes linking them)."""
    people = {p.stem: p for p in notes(root / WIKI / "people")}
    lowered = {s.lower(): s for s in people}
    seen = {}
    for stem, p in people.items():
        m = DATE_RE.search(frontmatter(p.read_text(encoding="utf-8")).get("last_contact", ""))
        if m:
            seen[stem] = parse_date(m.group(1))
    for p in notes(root / WIKI):
        if p.parent.name == "people":
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        d = note_date(p, text)
        if not d:
            continue
        for link in links(text):
            stem = lowered.get(link.lower().rsplit("/", 1)[-1])
            if stem and (seen.get(stem) is None or d > seen[stem]):
                seen[stem] = d
    return {s: seen.get(s) for s in people}


def context(root: Path, name: str) -> list:
    """(date, path, matching lines, sensitivity) for every wiki note that links [[name]], newest first."""
    target, hits = name.lower(), []
    for p in notes(root / WIKI):
        if p.relative_to(root).as_posix() in (INDEX, LOG):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if p.stem.lower() == target:
            summary = frontmatter(text).get("summary") or frontmatter(text).get("role") or ""
            hits.append((note_date(p, text), p.relative_to(root).as_posix(), [f"(the page itself) {summary}".strip()], sensitivity(text)))
        elif target in {l.lower().rsplit("/", 1)[-1] for l in links(text)}:
            lines = [l.strip() for l in text.splitlines() if target in l.lower() and "[[" in l]
            hits.append((note_date(p, text), p.relative_to(root).as_posix(), lines[:5], sensitivity(text)))
    return sorted(hits, key=lambda h: h[0] or date.min, reverse=True)
