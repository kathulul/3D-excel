"""Open loops (commitments), read straight from wiki markdown.

Task syntax is the Obsidian Tasks plugin's, so the same lines work in Obsidian:
    - [ ] Send the CMC budget memo @[[Jane Doe]] 📅 2026-12-15
No @owner means the task is mine; @owner means I'm waiting on them.
"""
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .vault import WIKI, notes, parse_date, sensitivity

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
                            parse_date(d.group(1)) if d else None, p.relative_to(root).as_posix(), tag))
    return sorted(out, key=lambda t: (t.due or date.max, t.text))


def mentions(task: Task, name: str) -> bool:
    """Owner or text names them; first name alone counts (tasks say "ask Priya")."""
    hay = f"{task.owner} {task.text}".lower()
    first = name.split()[0].lower() if name.split() else ""
    return name.lower() in hay or bool(first and re.search(rf"\b{re.escape(first)}\b", hay))
