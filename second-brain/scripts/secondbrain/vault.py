"""Vault layout and plain-markdown primitives shared by every command."""
import os
import re
from datetime import date
from pathlib import Path

# Karpathy LLM-wiki layers: raw/ (immutable captures), wiki/ (LLM-maintained), CLAUDE.md (schema).
RAW, WIKI, OUTPUTS = "raw", "wiki", "outputs"
WIKI_DIRS = ("topics", "people", "projects", "decisions", "meetings")
INDEX, LOG = f"{WIKI}/index.md", f"{WIKI}/log.md"

LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def vault_path(arg=None) -> Path:
    return Path(arg or os.environ.get("SECOND_BRAIN_DIR") or Path.home() / "SecondBrain").expanduser()


def notes(root: Path):
    """Markdown files under root, skipping hidden dirs (.obsidian, .git) and _templates."""
    for p in sorted(root.rglob("*.md")):
        rel = p.relative_to(root).parts
        if not any(part.startswith((".", "_")) for part in rel):
            yield p


def links(text: str) -> set:
    return {m.strip() for m in LINK_RE.findall(text)}


def frontmatter(text: str) -> dict:
    """Flat `key: value` YAML subset; enough for our own templates."""
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    out = {}
    for line in text[4:end].splitlines():
        key, sep, val = line.partition(":")
        if sep and key.strip() and not line.startswith((" ", "-")):
            out[key.strip()] = val.strip().strip('"')
    return out


def note_date(path: Path, text: str = None):
    """Date from frontmatter `date:`, else a YYYY-MM-DD in the filename or parent folder."""
    if text is None:
        text = path.read_text(encoding="utf-8", errors="replace")
    for candidate in (frontmatter(text).get("date", ""), path.stem, path.parent.name):
        m = DATE_RE.search(candidate)
        if m:
            try:
                return date.fromisoformat(m.group(1))
            except ValueError:
                pass
    return None


def slugify(text: str, limit: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:limit].rstrip("-") or "untitled"


def stems(root: Path) -> dict:
    """Obsidian resolves [[Link]] by filename; map lowercase stem -> path."""
    return {p.stem.lower(): p for p in notes(root)}
