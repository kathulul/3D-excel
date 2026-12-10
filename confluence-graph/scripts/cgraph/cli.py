"""`cgraph`: store Confluence page snapshots, record extracted relations, build and query the graph.

Claude does the crawling (via the Confluence connector) and the relation extraction; this does everything deterministic.
"""
import argparse
import json
import sys
from datetime import date

from . import graph, store, viz


def cmd_known(a, root):
    """Stored versions for a space, so the crawler fetches only new or changed pages."""
    for pid, version in store.known(root, a.space).items():
        print(f"{pid} {version}")


def cmd_save(a, root):
    meta = json.loads(a.meta)
    if not isinstance(meta, dict):
        raise ValueError("--meta must be a JSON object")
    body = open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read()
    try:
        path, status, flags = store.save(root, meta, body)
    except store.Blocked as e:
        print(f"NOT SAVED: {e}", file=sys.stderr)
        return 3  # 2 is argparse's usage error
    print(f"{status}: {path.relative_to(root)}" + (f"  [{', '.join(flags).upper()}]" if flags else ""))


def cmd_pending(a, root):
    rows = store.pending(root)
    for meta, size in rows:
        print(f"{meta['id']} | {meta['space']} | {meta['title']} | {size}c" + (f" | {meta['sensitivity']}" if meta.get("sensitivity") else ""))
    print(f"{len(rows)} page(s) need extraction" if rows else "nothing pending")


def cmd_relate(a, root):
    print(f"{a.page_id}: {store.relate(root, a.page_id, sys.stdin.read().split("\n"))} relation(s)")


def _load(root):
    path = root / store.OUT / "graph.json"
    if not path.exists():
        raise FileNotFoundError("no graph yet: run `cgraph build`")
    return json.loads(path.read_text(encoding="utf-8"))


def cmd_build(a, root):
    g = graph.build(root)
    if not g["nodes"]:
        print("no pages stored yet", file=sys.stderr)
        return 1
    out = root / store.OUT
    out.mkdir(parents=True, exist_ok=True)
    (out / "graph.json").write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    viz.write_html(g, out / "graph.html")
    lines = graph.findings(g, a.today)
    (out / "report.md").write_text("# Confluence map\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"built: {out / 'graph.html'}\n" + "\n".join(lines))


def _one(g, text):
    hits = graph.find(g, text)
    if not hits:
        raise ValueError(f"nothing matches {text!r}")
    return min(hits, key=lambda n: (len(n["label"]), -n["inbound"]))  # closest title wins


def cmd_query(a, root):
    g = _load(root)
    labels = {n["id"]: n["label"] for n in g["nodes"]}
    by_id = {n["id"]: n for n in g["nodes"]}
    hits = graph.find(g, a.text)
    for n in hits[:5]:
        print(f"{n['label']} [{n['type']}, {n.get('team', '')}, {n.get('updated', '')}] {n.get('url', '')}{graph.tag(n)}")
        hide = set() if a.all else graph.STRUCTURAL - {"links_to"}
        rels = [(l, o) for l, o in graph.neighbours(g, n["id"]) if l["relation"] not in hide | {"in_space"}]
        for link, other in sorted(rels, key=lambda x: x[0]["relation"])[:a.limit]:
            arrow = "→" if link["source"] == n["id"] else "←"
            ev = f': "{link["evidence"]}"' if link.get("evidence") else ""
            print(f"  {arrow} {link['relation']} {labels[other]}{ev}{graph.tag(by_id[link['source']])}")
    if not hits:
        print(f"nothing matches {a.text!r}")


def cmd_path(a, root):
    g = _load(root)
    start, goal = _one(g, a.start), _one(g, a.goal)
    chain = graph.path(g, start["id"], goal["id"])
    if chain is None:
        print(f"no connection between {start['label']} and {goal['label']}")
        return
    by_id = {n["id"]: n for n in g["nodes"]}
    print(start["label"])
    for l in chain:
        ev = f': "{l["evidence"]}"' if l.get("evidence") else ""
        print(f"  {l['relation']} ({by_id[l['source']]['label']} → {by_id[l['target']]['label']}){ev}{graph.tag(by_id[l['source']])}")


def build_parser():
    p = argparse.ArgumentParser(prog="cgraph", description=__doc__.split("\n")[0])
    p.add_argument("--dir", help="workspace (default: $CGRAPH_DIR or ~/ConfluenceGraph)")
    p.add_argument("--today", type=date.fromisoformat, default=date.today(), help=argparse.SUPPRESS)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_):
        s = sub.add_parser(name, help=help_)
        s.set_defaults(fn=fn)
        return s

    s = add("known", cmd_known, "stored page versions for a space")
    s.add_argument("space")
    s = add("save", cmd_save, "store a page snapshot (body on stdin or --file)")
    s.add_argument("--meta", required=True, help=f'JSON: required {", ".join(store.REQUIRED)}; optional {", ".join(store.OPTIONAL)}')
    s.add_argument("--file")
    add("pending", cmd_pending, "pages needing relation extraction (metadata only)")
    s = add("relate", cmd_relate, "record extracted relations for a page (JSONL on stdin)")
    s.add_argument("page_id")
    add("build", cmd_build, "build graph.json, graph.html and report.md")
    s = add("query", cmd_query, "a node and its relationships with evidence")
    s.add_argument("text")
    s.add_argument("--limit", type=int, default=25)
    s.add_argument("--all", action="store_true", help="include authorship and parent edges")
    s = add("path", cmd_path, "how two things connect")
    s.add_argument("start")
    s.add_argument("goal")
    return p


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    root = store.workspace(a.dir)
    try:
        return a.fn(a, root) or 0
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
