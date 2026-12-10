"""Vault layout and plain-markdown primitives shared by every command."""
import os
import re
from datetime import date
from pathlib import Path

# Karpathy LLM-wiki layers: raw/ (immutable captures), wiki/ (LLM-maintained), CLAUDE.md (schema).
RAW, WIKI, OUTPUTS = "raw", "wiki", "outputs"
WIKI_DIRS = ("topics", "people", "projects", "decisions", "meetings")
INDEX, LOG = f"{WIKI}/index.md", f"{WIKI}/log.md"

COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def pointer() -> Path:
    """~/.second-brain holds the vault path, so scheduled runs find it without env vars."""
    return Path.home() / ".second-brain"


def vault_path(arg=None) -> Path:
    if arg or os.environ.get("SECOND_BRAIN_DIR"):
        return Path(arg or os.environ["SECOND_BRAIN_DIR"]).expanduser()
    p = pointer()
    saved = p.read_text(encoding="utf-8").strip() if p.is_file() else ""
    return Path(saved).expanduser() if saved else Path.home() / "SecondBrain"


def notes(root: Path):
    """Markdown files under root, skipping hidden dirs (.obsidian, .git) and _templates."""
    for p in sorted(root.rglob("*.md")):
        rel = p.relative_to(root).parts
        if not any(part.startswith((".", "_")) for part in rel):
            yield p


def links(text: str) -> set:
    return {m.strip() for m in LINK_RE.findall(COMMENT_RE.sub("", text))}


def sensitivity(text: str) -> str:
    """Tag carried from a capture's frontmatter so derived output can't silently drop it."""
    return frontmatter(text).get("sensitivity", "")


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


def parse_date(s: str):
    try:
        return date.fromisoformat(s)
    except ValueError:
        return None


def note_date(path: Path, text: str = None):
    """Date from frontmatter `date:`, else a YYYY-MM-DD in the filename or parent folder."""
    if text is None:
        text = path.read_text(encoding="utf-8", errors="replace")
    for candidate in (frontmatter(text).get("date", ""), path.stem, path.parent.name):
        m = DATE_RE.search(candidate)
        if m and parse_date(m.group(1)):
            return parse_date(m.group(1))
    return None


def slugify(text: str, limit: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:limit].rstrip("-") or "untitled"


def resolver(root: Path):
    """Obsidian resolves [[Title]] by filename and [[folder/Title]] by path suffix; returns link -> bool."""
    paths = {p.relative_to(root).with_suffix("").as_posix().lower() for p in notes(root)}
    names = {p.rsplit("/", 1)[-1] for p in paths}

    def exists(link: str) -> bool:
        l = link.lower().removesuffix(".md")
        return l in names if "/" not in l else any(p == l or p.endswith("/" + l) for p in paths)
    return exists
