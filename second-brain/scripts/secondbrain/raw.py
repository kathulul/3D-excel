"""raw/ layer: immutable, deduplicated captures waiting to be compiled into the wiki."""
import hashlib
from datetime import date
from pathlib import Path

from . import safety
from .vault import RAW, slugify

MANIFEST = f"{RAW}/.ingested"


class Blocked(Exception):
    """Capture contains BLOCK-class data (PHI/credentials) and was not saved."""


def _id_hash(source_id: str) -> str:
    return hashlib.sha1(source_id.encode()).hexdigest()[:8]


def save(root: Path, source: str, title: str, body: str, day: date,
         source_id: str = "", meta: dict = None, redact: bool = False):
    """Write raw/<day>/<source>-<slug>-<hash>.md. Returns (path, created, flags)."""
    found = safety.scan(f"{title}\n{body}")
    if found["block"]:
        if not redact:
            kinds = sorted({k for k, _, _ in found["block"]})
            raise Blocked(f"blocked ({', '.join(kinds)}); skip this item and tell the user")
        title, body = safety.redact(title), safety.redact(body)

    h = _id_hash(source_id or f"{source}|{title}|{body}")
    existing = next((root / RAW).rglob(f"*-{h}.md"), None) if (root / RAW).exists() else None
    if existing:
        return existing, False, found["flag"]

    fields = {"source": source, "title": title, "date": day.isoformat(), "id": source_id, **(meta or {})}
    if found["flag"]:
        fields["sensitivity"] = ", ".join(found["flag"])
    head = "\n".join(f'{k}: "{" ".join(str(v).split()).replace(chr(34), chr(39))}"' for k, v in fields.items() if v)
    name = "sensitive" if found["flag"] else slugify(title)  # filenames become citation links
    path = root / RAW / day.isoformat() / f"{slugify(source, 20)}-{name}-{h}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{head}\n---\n\n{body.strip()}\n", encoding="utf-8")
    return path, True, found["flag"]


def _ingested(root: Path) -> set:
    m = root / MANIFEST
    return set(m.read_text(encoding="utf-8").split("\n")) - {""} if m.exists() else set()


def pending(root: Path) -> list:
    done = _ingested(root)
    raw = root / RAW
    files = sorted(raw.rglob("*.md")) if raw.exists() else []
    return [p for p in files if p.relative_to(root).as_posix() not in done]


def mark_ingested(root: Path, paths) -> int:
    rels = {Path(p).resolve().relative_to(root.resolve()).as_posix() for p in paths}
    new = rels - _ingested(root)
    if new:
        with (root / MANIFEST).open("a", encoding="utf-8") as f:
            f.writelines(r + "\n" for r in sorted(new))
    return len(new)
