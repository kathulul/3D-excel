"""Workspace layout: page snapshots, extracted relations, built outputs. Plain files, incremental by page version."""
import json
import os
import re
from pathlib import Path

from . import safety

PAGES, RELATIONS, OUT = "pages", "relations", "out"
REQUIRED = ("id", "space", "title", "version")
OPTIONAL = ("url", "author", "created", "updated", "parent_id", "labels", "team", "space_name")
RELATION_TYPES = ("references", "depends_on", "part_of", "owned_by", "implements", "decides",
                  "supersedes", "duplicates", "contradicts")
TARGET_KINDS = ("page", "team", "system", "project", "process", "person", "document", "other")
MAX_BODY = 30_000  # shortcut: long pages are truncated; raise if extraction misses late sections


class Blocked(Exception):
    """Page contains PHI or a credential and was not stored."""


def workspace(arg=None) -> Path:
    return Path(arg or os.environ.get("CGRAPH_DIR") or Path.home() / "ConfluenceGraph").expanduser()


def _safe_id(value: str, what: str) -> str:
    """Ids become file names: allow only what Confluence ids and space keys contain."""
    if not re.fullmatch(r"[A-Za-z0-9_~-]{1,64}", value or ""):
        raise ValueError(f"invalid {what}: {value!r}")
    return value


def page_path(root: Path, space: str, page_id: str) -> Path:
    return root / PAGES / _safe_id(space, "space") / f"{_safe_id(page_id, 'page id')}.md"


def read_page(path: Path):
    """(meta dict, body). Frontmatter lines are `key: <json>`."""
    text = path.read_text(encoding="utf-8")
    head, _, body = text.partition("\n---\n")
    meta = {}
    for line in head.split("\n")[1:]:  # not splitlines(): U+2028 inside a title is data
        key, sep, val = line.partition(": ")
        if sep:
            meta[key] = json.loads(val)
    return meta, body


def pages(root: Path):
    for p in sorted((root / PAGES).glob("*/*.md")):
        yield read_page(p)


def known(root: Path, space: str) -> dict:
    """page id -> stored (or blocked) version, so the crawler fetches only new or changed bodies."""
    folder = root / PAGES / _safe_id(space, "space")
    if not folder.exists():
        return {}
    out = {p.stem: read_page(p)[0].get("version") for p in sorted(folder.glob("*.md"))}
    out.update({p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.blocked"))})
    return out


def save(root: Path, meta: dict, body: str):
    """Store one page snapshot. Returns (path, status, flags); status is saved | unchanged."""
    missing = [k for k in REQUIRED if not str(meta.get(k, "")).strip()]
    if missing:
        raise ValueError(f"missing meta: {', '.join(missing)}")
    path = page_path(root, str(meta["space"]), str(meta["id"]))
    if path.exists() and str(read_page(path)[0].get("version")) == str(meta["version"]):
        return path, "unchanged", []
    if path.with_suffix(".blocked").exists() and json.loads(path.with_suffix(".blocked").read_text()) == meta["version"]:
        raise Blocked("blocked earlier at this version; skip this page")
    tomb = path.with_suffix(".blocked")
    found = safety.scan("\n".join([body, *map(str, meta.values())]))
    if found["block"]:
        # drop any older clean snapshot and remember this version, so later crawls skip it instead of refetching
        path.unlink(missing_ok=True)
        relations_path(root, str(meta["id"])).unlink(missing_ok=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        tomb.write_text(json.dumps(meta["version"]), encoding="utf-8")
        raise Blocked(f"blocked ({', '.join(sorted({k for k, _, _ in found['block']}))}); skip this page")
    tomb.unlink(missing_ok=True)
    clean = {k: meta[k] for k in (*REQUIRED, *OPTIONAL) if meta.get(k) not in (None, "", [])}
    if found["flag"]:
        clean["sensitivity"] = ", ".join(found["flag"])
    head = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in clean.items())
    path.parent.mkdir(parents=True, exist_ok=True)
    body = body.strip()
    path.write_text(f"---\n{head}\n---\n{body[:MAX_BODY]}\n", encoding="utf-8")
    return path, "saved (truncated)" if len(body) > MAX_BODY else "saved", found["flag"]


def relations_path(root: Path, page_id: str) -> Path:
    return root / RELATIONS / f"{_safe_id(page_id, 'page id')}.jsonl"


def pending(root: Path) -> list:
    """Pages whose relations are missing or were extracted from an older version."""
    out = []
    for meta, body in pages(root):
        rp = relations_path(root, str(meta["id"]))
        done = rp.exists() and json.loads(rp.read_text(encoding="utf-8").split("\n", 1)[0]).get("version") == meta["version"]
        if not done:
            out.append((meta, len(body)))
    return out


def relate(root: Path, page_id: str, lines) -> int:
    """Validate extracted relations (JSONL) and replace the page's relation file. Returns count kept."""
    matches = list((root / PAGES).glob(f"*/{_safe_id(page_id, 'page id')}.md"))
    if not matches:
        raise ValueError(f"unknown page id: {page_id}")
    meta, _ = read_page(matches[0])
    kept = []
    for n, line in enumerate(l for l in lines if l.strip()):
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            raise ValueError(f"line {n + 1}: not JSON ({e.msg})")
        target, rtype = str(r.get("target", "")).strip(), r.get("type")
        if not target or rtype not in RELATION_TYPES:
            raise ValueError(f"line {n + 1}: need target and type in {RELATION_TYPES}")
        kept.append({
            "target": target[:200],
            "type": rtype,
            "kind": r.get("kind") if r.get("kind") in TARGET_KINDS else "other",
            "evidence": str(r.get("evidence", ""))[:240],
            "confidence": max(0.0, min(1.0, float(r.get("confidence", 0.7)))),
        })
    path = relations_path(root, page_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in [{"version": meta["version"]}, *kept]) + "\n",
                    encoding="utf-8")
    return len(kept)


def relations(root: Path, page_id: str) -> list:
    path = relations_path(root, page_id)
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").split("\n")[1:] if l.strip()]
