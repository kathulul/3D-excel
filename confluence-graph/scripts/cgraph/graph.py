"""Build the graph from snapshots + extracted relations; communities, findings, path and query."""
import re
from collections import Counter, defaultdict, deque
from datetime import date

from . import store

PAGE_URL_ID = re.compile(r"/pages/(\d+)")
WIKILINK = re.compile(r"\[\[([^\]|#]+)")
STRUCTURAL = {"in_space", "child_of", "links_to", "authored_by"}


def norm(text: str) -> str:
    # shortcut: exact match after case/punctuation folding; add an alias table if teams use many spellings
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _day(value):
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def build(root) -> dict:
    """Node-link dict (networkx/graphify style): {'nodes': [...], 'links': [...]}."""
    nodes, links = {}, []
    by_title = {}
    snapshots = list(store.pages(root))

    def node(nid, **attrs):
        nodes.setdefault(nid, {"id": nid, **attrs})
        return nid

    for meta, _ in snapshots:
        by_title.setdefault(norm(meta["title"]), f"page:{meta['id']}")

    for meta, body in snapshots:
        pid = node(f"page:{meta['id']}", type="page", label=meta["title"], space=meta["space"],
                   team=meta.get("team") or meta.get("space_name") or meta["space"], url=meta.get("url", ""),
                   created=str(meta.get("created", ""))[:10], updated=str(meta.get("updated", ""))[:10],
                   sensitivity=meta.get("sensitivity", ""))
        sid = node(f"space:{meta['space']}", type="space", label=meta.get("space_name") or meta["space"],
                   space=meta["space"], team=nodes[pid]["team"])
        links.append({"source": pid, "target": sid, "relation": "in_space"})
        if meta.get("parent_id"):
            links.append({"source": pid, "target": f"page:{meta['parent_id']}", "relation": "child_of"})
        if meta.get("author"):
            aid = node(f"person:{norm(meta['author'])}", type="person", label=meta["author"])
            links.append({"source": pid, "target": aid, "relation": "authored_by"})
        targets = {f"page:{m}" for m in PAGE_URL_ID.findall(body)}
        targets |= {by_title[norm(t)] for t in WIKILINK.findall(body) if norm(t) in by_title}
        for t in sorted(targets - {pid}):
            links.append({"source": pid, "target": t, "relation": "links_to"})
        for r in store.relations(root, str(meta["id"])):
            key = norm(r["target"])
            tid = by_title.get(key) or node(f"{r['kind']}:{key}", type=r["kind"], label=r["target"])
            if tid != pid:
                links.append({"source": pid, "target": tid, "relation": r["type"],
                              "evidence": r["evidence"], "confidence": r["confidence"]})

    links = [l for l in links if l["target"] in nodes]  # parents/links outside the crawled scope
    for l in links:
        l["provenance"] = "EXTRACTED" if l["relation"] in STRUCTURAL else (
            "INFERRED" if l.get("confidence", 0) >= 0.5 else "AMBIGUOUS")
    communities = _communities(nodes, links)
    inbound = Counter(l["target"] for l in links if l["relation"] not in {"in_space", "authored_by"})
    for nid, n in nodes.items():
        n["community"] = communities[nid]
        n["inbound"] = inbound[nid]
    return {"directed": True, "multigraph": True, "graph": {}, "nodes": list(nodes.values()), "links": links}


def _communities(nodes, links) -> dict:
    """Deterministic label propagation on content edges (space/author edges would just recreate spaces)."""
    adj = defaultdict(list)
    for l in links:
        if l["relation"] not in {"in_space", "authored_by"}:
            adj[l["source"]].append(l["target"])
            adj[l["target"]].append(l["source"])
    label = {nid: nid for nid in nodes}
    order = sorted(nodes)
    for _ in range(20):
        changed = False
        for nid in order:
            if not adj[nid]:
                continue
            counts = Counter(label[m] for m in adj[nid])
            best = min(counts, key=lambda k: (-counts[k], k))
            if best != label[nid] and counts[best] >= counts.get(label[nid], 0):
                label[nid], changed = best, True
        if not changed:
            break
    sizes = Counter(label.values())
    ids = {lab: i for i, lab in enumerate(sorted(sizes, key=lambda x: (-sizes[x], x)))}  # 0 = largest
    return {nid: ids[lab] for nid, lab in label.items()}


def findings(g: dict, today: date) -> list:
    """Short, decision-useful lines for report.md."""
    nodes = {n["id"]: n for n in g["nodes"]}
    content = [l for l in g["links"] if l["relation"] not in {"in_space", "authored_by"}]
    pages_ = [n for n in nodes.values() if n["type"] == "page"]
    out = [f"{len(pages_)} pages, {sum(n['type'] == 'space' for n in nodes.values())} spaces, "
           f"{sum(n['type'] not in ('page', 'space', 'person') for n in nodes.values())} entities, {len(content)} relationships"]

    hubs = sorted((n for n in nodes.values() if n["type"] != "space"), key=lambda n: -n["inbound"])[:8]
    if hubs and hubs[0]["inbound"]:
        out.append("## Most referenced")
        out += [f"- {n['label']} ({n.get('team') or n['type']}): {n['inbound']} inbound" for n in hubs if n["inbound"]]

    spaces_by_node = defaultdict(set)
    for l in content:
        for a, b in ((l["source"], l["target"]), (l["target"], l["source"])):
            if nodes[b].get("space"):
                spaces_by_node[a].add(nodes[b]["space"])
    bridges = sorted(((len(s), nid) for nid, s in spaces_by_node.items() if len(s) >= 3), reverse=True)[:8]
    if bridges:
        out.append("## Cross-team bridges (connect 3+ spaces)")
        out += [f"- {nodes[nid]['label']}: {k} spaces" for k, nid in bridges]

    stale = [n for n in pages_ if n["inbound"] >= 3 and _day(n["updated"]) and (today - _day(n["updated"])).days > 365]
    if stale:
        out.append("## Stale but relied on (3+ inbound, not updated in a year)")
        out += [f"- {n['label']} ({n['team']}): last updated {n['updated']}, {n['inbound']} inbound" for n in sorted(stale, key=lambda n: n["updated"])[:8]]

    flagged = [(l, nodes[l["source"]], nodes[l["target"]]) for l in content if l["relation"] in ("contradicts", "duplicates", "supersedes")]
    titles = defaultdict(set)
    for n in pages_:
        titles[norm(n["label"])].add(n["space"])
    same_title = [t for t, s in titles.items() if len(s) > 1]
    if flagged or same_title:
        out.append("## Conflicts and duplicates")
        out += [f"- {s['label']} {l['relation']} {t['label']}: \"{l.get('evidence', '')}\"" for l, s, t in flagged[:10]]
        out += [f"- Same title in {len(titles[t])} spaces: {t}" for t in same_title[:5]]

    team_pairs = Counter()
    for l in content:
        a, b = nodes[l["source"]].get("team"), nodes[l["target"]].get("team")
        if a and b and a != b:
            team_pairs[tuple(sorted((a, b)))] += 1
    if team_pairs:
        out.append("## Strongest team-to-team links")
        out += [f"- {a} and {b}: {k}" for (a, b), k in team_pairs.most_common(6)]

    linked = {l["source"] for l in content} | {l["target"] for l in content}
    orphans = [n for n in pages_ if n["id"] not in linked]
    if orphans:
        out.append(f"Orphans: {len(orphans)} pages with no links in or out")
    return out


def _undirected(g):
    adj = defaultdict(list)
    for l in g["links"]:
        adj[l["source"]].append((l["target"], l))
        adj[l["target"]].append((l["source"], l))
    return adj


def find(g: dict, text: str) -> list:
    words = norm(text).split()
    return [n for n in g["nodes"] if words and all(w in norm(n["label"]) for w in words)]


def neighbours(g: dict, nid: str) -> list:
    return [(l, other) for other, l in _undirected(g)[nid]]


def path(g: dict, start: str, goal: str):
    """Shortest chain of (link, node) from start to goal, ignoring direction; None if unconnected."""
    adj, prev, seen = _undirected(g), {}, {start}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        if cur == goal:
            chain = []
            while cur != start:
                cur, link = prev[cur]
                chain.append(link)
            return chain[::-1]
        for nxt, link in adj[cur]:
            if nxt not in seen and not (link["relation"] in {"in_space", "authored_by"} and nxt != goal):
                seen.add(nxt)
                prev[nxt] = (cur, link)
                queue.append(nxt)
    return None
