"""Open loops (commitments) and relationship recency, read straight from wiki markdown.

Task syntax is the Obsidian Tasks plugin's, so the same lines work in Obsidian:
    - [ ] Send the CMC budget memo @[[Jane Doe]] 📅 2026-12-15
No @owner means the task is mine; @owner means I'm waiting on them.
"""
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .vault import DATE_RE, WIKI, frontmatter, links, note_date, notes, sensitivity

TASK_RE = re.compile(r"^\s*[-*] \[([ xX])\] (.+)$", re.M)
OWNER_RE = re.compile(r"(?<![\w.])@(?:\[\[([^\]|]+)(?:\|[^\]]*)?\]\]|([A-Za-z][\w.-]*))")
DUE_RE = re.compile(r"(?:📅|due::?)\s*(\d{4}-\d{2}-\d{2})")


@dataclass
class Task:
    text: str
    owner: str  # "" = me
    due: date | None
    source: str
    sensitivity: str = ""

    def overdue(self, today: date) -> bool:
        return bool(self.due and self.due < today)


def _parse_due(s):
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def open_tasks(root: Path) -> list:
    out = []
    for p in notes(root / WIKI):
        text = p.read_text(encoding="utf-8", errors="replace")
        tag = sensitivity(text)
        for done, body in TASK_RE.findall(text):
            if done != " ":
                continue
            o = OWNER_RE.search(body)
            owner = (o.group(1) or o.group(2)).strip() if o else ""
            d = DUE_RE.search(body)
            out.append(Task(body.strip(), "" if owner.lower() == "me" else owner,
                            _parse_due(d.group(1)) if d else None, p.relative_to(root).as_posix(), tag))
    return sorted(out, key=lambda t: (t.due or date.max, t.text))


def mentions(task: Task, name: str) -> bool:
    """Owner or text names them; first name alone counts (tasks say "ask Priya")."""
    hay = f"{task.owner} {task.text}".lower()
    first = name.split()[0].lower() if name.split() else ""
    return name.lower() in hay or bool(first and re.search(rf"\b{re.escape(first)}\b", hay))


def last_contact(root: Path) -> dict:
    """person page stem -> most recent date: max(page's `last_contact:`, dated notes linking them)."""
    people = {p.stem: p for p in notes(root / WIKI / "people")}
    lowered = {s.lower(): s for s in people}
    seen = {}
    for stem, p in people.items():
        m = DATE_RE.search(frontmatter(p.read_text(encoding="utf-8")).get("last_contact", ""))
        if m:
            seen[stem] = _parse_due(m.group(1))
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
        text = p.read_text(encoding="utf-8", errors="replace")
        if target in {l.lower().rsplit("/", 1)[-1] for l in links(text)}:
            lines = [l.strip() for l in text.splitlines() if target in l.lower() and "[[" in l]
            hits.append((note_date(p, text), p.relative_to(root).as_posix(), lines[:5], sensitivity(text)))
    return sorted(hits, key=lambda h: h[0] or date.min, reverse=True)
