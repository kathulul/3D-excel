"""wiki/ layer: the append-only log and the deterministic half of `lint`."""
import re
from datetime import date
from pathlib import Path

from .vault import INDEX, LOG, WIKI, links, notes, resolver

LOG_RE = re.compile(r"^## \[(\d{4}-\d{2}-\d{2})\] (\w[\w-]*) \| (.*)$", re.M)


def log(root: Path, op: str, title: str, day: date, details: str = "") -> None:
    """Karpathy log convention: `## [YYYY-MM-DD] op | title`, greppable by date and op."""
    path = root / LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = f"\n## [{day.isoformat()}] {op} | {title.strip()}\n"
    if details.strip():
        entry += f"\n{details.strip()}\n"
    with path.open("a", encoding="utf-8") as f:
        f.write(entry)


def last(root: Path, op: str):
    path = root / LOG
    if not path.exists():
        return None
    days = [d for d, o, _ in LOG_RE.findall(path.read_text(encoding="utf-8")) if o == op]
    return date.fromisoformat(max(days)) if days else None


def lint(root: Path) -> dict:
    """Structural problems an LLM shouldn't spend tokens finding."""
    wiki = root / WIKI
    exists = resolver(root)
    pages = [p for p in notes(wiki) if p.relative_to(root).as_posix() not in (INDEX, LOG)]
    out_links = {p: links(p.read_text(encoding="utf-8", errors="replace")) for p in pages}
    index = root / INDEX
    indexed = {l.lower() for l in links(index.read_text(encoding="utf-8"))} if index.exists() else set()
    tail = lambda l: l.lower().removesuffix(".md").rsplit("/", 1)[-1]
    indexed = {tail(l) for l in indexed}
    inbound = {tail(l) for p, ls in out_links.items() for l in ls if tail(l) != p.stem.lower()}

    rel = lambda p: p.relative_to(root).as_posix()
    return {
        "broken": sorted(f"{rel(p)} -> [[{l}]]" for p, ls in out_links.items() for l in ls if not exists(l)),
        "orphans": sorted(rel(p) for p in pages if p.stem.lower() not in inbound | indexed),
        "unindexed": sorted(rel(p) for p in pages if p.stem.lower() not in indexed),
    }
